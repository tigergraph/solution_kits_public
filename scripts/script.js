import { globSync } from "glob";
import { parse } from "yaml";
import fs from "fs";
import path from "path";
import "dotenv/config";
import AWS from "aws-sdk";
import mime from "mime";
import zlib from "zlib";
import { renderMarkdown } from "./markdown.js";

const defaultBucketName = "tigergraph-solution-kits";
const disableCacheControl = "max-age=0,no-cache,no-store";
const imageCacheControl = "max-age=86400"; // cache image for  1 day

function getBucketName() {
  return process.env.BUCKET_NAME || defaultBucketName;
}

function isProductionEnv() {
  return getBucketName() !== defaultBucketName;
}

const s3 = new AWS.S3();
const commonBucketConfig = {
  Bucket: getBucketName(),
};


function toS3Key(p) {
  return p.split(path.sep).join("/");
}
function toLocalPathFromS3Key(k) {
  return k.split("/").join(path.sep);
}


function mdToHtmlKey(markdownFile) {
  const htmlLocalPath = path.join(
    path.dirname(markdownFile),
    path.basename(markdownFile, path.extname(markdownFile)) + ".html"
  );
  return toS3Key(htmlLocalPath);
}


function findReadmeFile(solutionDir) {
  try {
    const files = fs.readdirSync(solutionDir);
    const readme = files.find((f) => f.toLowerCase() === "readme.md");
    return readme ? path.join(solutionDir, readme) : null;
  } catch (_) {
    return null;
  }
}

async function syncFile(file, cacheControl = disableCacheControl) {
  const fileStat = fs.statSync(file);
  const s3Key = toS3Key(file);

  let shouldUpload = true;
  try {
    const object = await s3
      .headObject({
        Bucket: getBucketName(),
        Key: s3Key,
      })
      .promise();

    const length = object.ContentLength;
    const fileLength = fileStat.size;

    // github action use git checkout and will make the following compare failed
    // object.Metadata.mtimems === String(fileStat.mtimeMs)

    if (length === fileLength) {
      shouldUpload = false;
    }
  } catch (error) {
    if (error.code === "NotFound") {
      // keep shouldUpload = true
    } else {
      shouldUpload = false;
    }
  }

  console.log(file, shouldUpload);
  if (shouldUpload) {
    const params = {
      ...commonBucketConfig,
      Key: s3Key,
      Body: fs.readFileSync(file),
      ContentType: mime.getType(path.extname(file)),
      CacheControl: cacheControl,
      Metadata: {
        mtimeMs: String(fileStat.mtimeMs),
      },
    };

    try {
      const data = await s3.upload(params).promise();
      console.log(`${s3Key} => ${data.Location}`);
      return data.Location;
    } catch (error) {
      console.error(`Error uploading ${file}:`, error);
    }
  }

  return `https://${getBucketName()}.s3.us-west-1.amazonaws.com/${s3Key}`;
}

async function syncFolder(folder, cacheControl = disableCacheControl) {
  const result = await s3
    .listObjectsV2({
      Bucket: getBucketName(),
      Prefix: toS3Key(folder),
    })
    .promise();

  const conents = result.Contents || []; // small robustness improvement (both branches assumed Contents exists)

  // delete all remote file not existed on local
  for (let content of conents) {
    const localPath = toLocalPathFromS3Key(content.Key);
    if (!fs.existsSync(localPath)) {
      console.log(`${content.Key} not existed on local, delete it.`);
      await s3
        .deleteObject({
          Bucket: getBucketName(),
          Key: content.Key,
        })
        .promise();
    }
  }

  const files = globSync([`${folder}/*`, `${folder}/*/*`]);
  let results = [];
  for (let file of files) {
    if (fs.lstatSync(file).isDirectory()) {
      continue;
    }
    results.push(await syncFile(file, cacheControl));
  }
  return results;
}

function getAllSolutions() {
  const metaFiles = globSync("**/meta/meta.yml", {
    ignore: ["solution_kits/scripts/**"],
  });

  return metaFiles.map((file) => file.slice(0, -"/meta/meta.yml".length));
}

async function getSolution(dir) {
  console.log("\n\nProcessing", dir, "...");
  const file = fs.readFileSync(`${dir}/meta/meta.yml`, "utf8");
  const content = parse(file);

  let iconPath = "";
  if (fs.existsSync(`${dir}/meta/icon.png`)) {
    iconPath = `${dir}/meta/icon.png`;
  } else if (fs.existsSync(`${dir}/meta/icon.jpg`)) {
    iconPath = `${dir}/meta/icon.jpg`;
  } else if (fs.existsSync(`${dir}/meta/icon.svg`)) {
    iconPath = `${dir}/meta/icon.svg`;
  }

  if (iconPath) {
    content.metadata.icon = await syncFile(iconPath);
  }

  content.metadata.images = await syncFolder(
    `${dir}/meta/images`,
    imageCacheControl
  );
  content.metadata.images.sort();

  content.metadata.provider = content.metadata.provider || "TigerGraph";
  content.metadata.algorithms = content.metadata.algorithms || [];

  await syncFolder(`${dir}/data`);

  // We assume the model and doc folders contains markdown files
  await syncFolder(`${dir}/model`);
  await syncFolder(`${dir}/doc`);

  const insightsFiles = globSync(`${dir}/meta/Insights*.json`);
  content.metadata.hasInsights = insightsFiles.length > 0;

  // KEEP (from main): docLinks behavior stays the same so Savanna panes keep working
  const markdownFiles = globSync([`${dir}/model/**/*.md`, `${dir}/doc/**/*.md`]);
  const htmlFiles = [];

  for (let markdownFile of markdownFiles) {
    const html = renderMarkdown(dir, markdownFile);

    // UPDATED (merge helper):
    // safer extension replacement + consistent S3 key formatting
    const htmlKey = mdToHtmlKey(markdownFile);

    const params = {
      ...commonBucketConfig,
      Key: htmlKey,
      Body: html,
      ContentType: "text/html",
      CacheControl: disableCacheControl,
    };

    try {
      const data = await s3.upload(params).promise();
      console.log(`${htmlKey} => ${data.Location}`);
      htmlFiles.push(data.Location);
    } catch (error) {
      console.error("Error uploading html file:", error);
      process.exit(1);
    }
  }

  const readmeFile = findReadmeFile(dir);
  if (readmeFile) {
    const html = renderMarkdown(dir, readmeFile);
    const htmlKey = mdToHtmlKey(readmeFile);

    const params = {
      ...commonBucketConfig,
      Key: htmlKey,
      Body: html,
      ContentType: "text/html",
      CacheControl: disableCacheControl,
    };

    try {
      const data = await s3.upload(params).promise();
      console.log(`${htmlKey} => ${data.Location}`);

      content.metadata.readme = data.Location;
    } catch (error) {
      console.error("Error uploading README html file:", error);
      process.exit(1);
    }
  }

  content.metadata.docLinks = htmlFiles;
  return content;
}

function concatFiles(files) {
  const fileContents = files.map((file) => fs.readFileSync(file, "utf8"));

  let content = "";
  for (let i = 0; i < files.length; i++) {
    content += "#File: " + files[i] + "\n";
    content += fileContents[i];
    content += "\n\n";
  }

  return content;
}

function concatFilesForQuery(files, lastFiles, graphName, is_library) {
  let content = is_library ? `` : `USE GRAPH ${graphName}\n`;

  const fileContents = files.map((file) => fs.readFileSync(file, "utf8"));
  for (let i = 0; i < files.length; i++) {
    content += "#File: " + files[i] + "\n";
    content += fileContents[i];
    content += "\n\n";
  }

  // We assume the library do not have any queries to install
  if (!is_library) {
    content += `INSTALL QUERY ALL\n`;
  }

  const lastFileContents = lastFiles.map((file) => fs.readFileSync(file, "utf8"));
  for (let i = 0; i < lastFiles.length; i++) {
    content += "#File: " + lastFiles[i] + "\n";
    content += lastFileContents[i];
    content += "\n\n";
  }

  return content;
}

function concatFilesForLastFile(lastFiles, graphName, is_library) {
  if (is_library) {
    return undefined;
  }

  if (lastFiles.length === 0) {
    return undefined;
  }

  let content = `USE GRAPH ${graphName}\n`;
  const lastFileContents = lastFiles.map((file) => fs.readFileSync(file, "utf8"));
  for (let i = 0; i < lastFiles.length; i++) {
    content += lastFileContents[i];
    content += "\n";
  }

  return content;
}

// we need to concat loading job files separately
// replace bucket name in loading job files
function concatLoadingFiles(files) {
  const fileContents = files
    .map((file) => fs.readFileSync(file, "utf8"))
    .map((content) => content.replaceAll("tigergraph-solution-kits", getBucketName()));

  let content = "";
  for (let i = 0; i < files.length; i++) {
    content += "#File: " + files[i] + "\n";
    content += fileContents[i];
    content += "\n\n";
  }

  return content;
}

async function getSolutionDetail(dir, first, last, graphName, is_library) {
  const schemaFiles = globSync(`${dir}/schema/*.gsql`);
  const schema = concatFiles(schemaFiles);

  let schemaJSON = "";
  try {
    schemaJSON = fs.readFileSync(`${dir}/meta/schema.json`, "utf8");
  } catch (error) {}
  let styleJSON = "";
  try {
    styleJSON = fs.readFileSync(`${dir}/meta/style.json`, "utf8");
  } catch (error) {}

  const queryFiles = globSync([`${dir}/queries/*.gsql`, `${dir}/queries/*/*.gsql`]);

  const firstFiles = [];
  for (let file of first) {
    const p = `${dir}/queries/${file}`;
    if (queryFiles.includes(p)) {
      firstFiles.push(p);
    }
  }
  const lastFiles = [];
  for (let file of last) {
    const p = `${dir}/queries/${file}`;
    if (queryFiles.includes(p)) {
      lastFiles.push(p);
    }
  }

  const middleFiles = queryFiles.filter(
    (f) => !firstFiles.includes(f) && !lastFiles.includes(f)
  );

  const query = concatFilesForQuery(
    [...firstFiles, ...middleFiles],
    lastFiles,
    graphName,
    is_library
  );

  const lastQuery = concatFilesForLastFile(lastFiles, graphName, is_library);

  const sampleLoadingJobFiles = globSync(`${dir}/loading_job/*.gsql`);
  const sampleLoadingJob = concatLoadingFiles(sampleLoadingJobFiles);

  const resetFiles = globSync(`${dir}/reset/*.gsql`);
  const reset = concatFiles(resetFiles);

  const insightsFiles = globSync(`${dir}/meta/Insights*.json`);
  const insightsApplications = [];
  for (let insightsFile of insightsFiles) {
    const application = JSON.parse(fs.readFileSync(`${insightsFile}`, "utf8"));
    insightsApplications.push(application);
  }

  return {
    schema,
    schemaJSON: schemaJSON ? JSON.parse(schemaJSON) : undefined,
    styleJSON: styleJSON ? JSON.parse(styleJSON) : undefined,
    query,
    lastQuery,
    sampleLoadingJob,
    reset,
    insightsApplications,
  };
}

async function main() {
  const solutions = getAllSolutions();
  const metadataList = [];

  for (let solution of solutions) {
    const { metadata, queries: { first, last } = {} } = await getSolution(solution);

    if (metadata.production === false) {
      console.log("hide solution", metadata.name);
      continue;
    }

    metadataList.push({
      ...metadata, // includes metadata.readme when present (ADDED path)
      path: solution,
    });

    const solutionDetails = await getSolutionDetail(
      solution,
      first || [],
      last || [],
      metadata.graph,
      metadata.is_library
    );

    const params = {
      ...commonBucketConfig,
      Key: `${solution}/meta.json`,
      Body: zlib.gzipSync(JSON.stringify(solutionDetails)),
      ContentType: "application/json",
      CacheControl: disableCacheControl,
      ContentEncoding: "gzip",
    };

    try {
      const data = await s3.upload(params).promise();
      console.log(`${solution}/meta.json => ${data.Location}`);
    } catch (error) {
      console.error(`Error uploading ${solution}:`, error);
      process.exit(1);
    }
  }

  // list.json now also contains metadata.readme per solution (ADDED)
  const params = {
    ...commonBucketConfig,
    Key: "list.json",
    Body: zlib.gzipSync(JSON.stringify(metadataList)),
    ContentType: "application/json",
    CacheControl: disableCacheControl,
    ContentEncoding: "gzip",
  };

  try {
    const data = await s3.upload(params).promise();
    console.log(`list.json => ${data.Location}`);
  } catch (error) {
    console.error("Error uploading solution list:", error);
    process.exit(1);
  }

  try {
    const data = await s3
      .upload({
        ...commonBucketConfig,
        Key: "favicon.ico",
        Body: fs.readFileSync("scripts/favicon.ico"),
        ContentType: mime.getType(path.extname("scripts/favicon.ico")),
        CacheControl: imageCacheControl,
      })
      .promise();
    console.log(`favicon.json => ${data.Location}`);
  } catch (error) {
    console.error("Error uploading favicon:", error);
    process.exit(1);
  }

  await syncFolder(`global/udfs`);
}

main();

async function generateFileForImportSolution() {
  const dir = "solution_metadata";
  const list_data = [];
  const solutions = getAllSolutions();
  const metadataList = [];

  fs.mkdirSync(dir, { recursive: true });

  for (let solution of solutions) {
    const { metadata, queries: { first, last } = {} } = await getSolution(solution);

    if (metadata.production === false) {
      console.log("hide solution", metadata.name);
      continue;
    }

    const solutionDetails = await getSolutionDetail(
      solution,
      first || [],
      last || [],
      metadata.graph,
      metadata.is_library
    );

    if (metadata.icon) {
      metadata.icon = dir + "/" + metadata.icon.slice(metadata.icon.indexOf(solution));
    }
    if (metadata.images) {
      metadata.images = metadata.images.map((image) => {
        return dir + "/" + image.slice(image.indexOf(solution));
      });
    }

    metadataList.push({
      ...metadata,
      path: solution,
      initQuery: solutionDetails.lastQuery,
    });


    if (!metadata.is_library) {
      // https://tigergraph-solution-kits-prod.s3.us-west-1.amazonaws.com/<solution>/4.x/solution_with_data.tar.gz
      const solution_with_data = `https://tigergraph-solution-kits-prod.s3.us-west-1.amazonaws.com/${solution}/4.x/solution_with_data.tar.gz`;
      const solution_without_data = `https://tigergraph-solution-kits-prod.s3.us-west-1.amazonaws.com/${solution}/4.x/solution_without_data.tar.gz`;
      list_data.push({
        name: metadata.name,
        path: solution,
        graph: metadata.graph,
        solution_with_data,
        solution_without_data,
      });
    }

    // copy images and icon (kept from dev branch)
    fs.mkdirSync(`${dir}/${solution}/meta`, { recursive: true });

    if (fs.existsSync(`${solution}/meta/icon.png`)) {
      fs.copyFileSync(`${solution}/meta/icon.png`, `${dir}/${solution}/meta/icon.png`);
    } else if (fs.existsSync(`${solution}/meta/icon.jpg`)) {
      fs.copyFileSync(`${solution}/meta/icon.jpg`, `${dir}/${solution}/meta/icon.jpg`);
    } else if (fs.existsSync(`${solution}/meta/icon.svg`)) {
      fs.copyFileSync(`${solution}/meta/icon.svg`, `${dir}/${solution}/meta/icon.svg`);
    }

    if (fs.existsSync(`${solution}/meta/images`)) {
      fs.mkdirSync(`${dir}/${solution}/meta/images`, { recursive: true });
      const images = globSync([`${solution}/meta/images/*`]);
      for (let image of images) {
        const fileName = path.basename(image);
        fs.copyFileSync(image, `${dir}/${solution}/meta/images/${fileName}`);
      }
    }
  }

  fs.writeFileSync(`${dir}/solution_list.json`, JSON.stringify(metadataList, null, 2));
  fs.writeFileSync(`${dir}/solution_data.json`, JSON.stringify(list_data, null, 2));
}
