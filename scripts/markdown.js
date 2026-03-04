import fs from "fs";
import { basename, extname } from "path";
import { marked } from "marked";

function capitalize(s) {
  return s[0].toUpperCase() + s.slice(1);
}

function normalizeName(name) {
  return name.split("_").map(capitalize).join(" ");
}

export function renderMarkdown(solution, file) {
  const content = fs.readFileSync(file, { encoding: "utf8" });

  // Convert Markdown to HTML
  const htmlContent = marked(content);

  const solutionId = basename(solution, extname(solution));
  const fileId = basename(file, extname(file));

  // Wrap the HTML content with the necessary HTML and CSS
  const htmlTemplate = `
    <!DOCTYPE html>
    <html>
      <head>
        <meta charset="utf-8">
        <link rel="icon" type="image/svg+xml"  sizes="any" href="/favicon.ico" />
        <meta name="viewport" content="width=device-width, initial-scale=1.0" />    
        <title>TigerGraph - ${normalizeName(solutionId)} - ${normalizeName(fileId)}</title>

        <script>
          (function () {
            try {
              var params = new URLSearchParams(window.location.search);
              var theme = (params.get('theme') || 'light').toLowerCase();
              var bg = theme === 'dark' ? 'rgb(23, 23, 23)' : 'rgb(255, 255, 255)';
              var fg = theme === 'dark' ? 'rgb(234, 236, 239)' : 'rgb(44, 50, 55)';
              // Set background ASAP before stylesheet loads
              document.documentElement.style.backgroundColor = bg;
              document.addEventListener('DOMContentLoaded', function () {
                document.body.style.backgroundColor = bg;
                document.body.style.color = fg;
                var md = document.querySelector('article.markdown-body');
                if (md) { md.style.color = fg; }
              });
              // Inject the correct theme stylesheet without flicker
              var link = document.createElement('link');
              link.id = 'md-theme';
              link.rel = 'stylesheet';
              link.href = theme === 'dark'
                ? 'https://cdnjs.cloudflare.com/ajax/libs/github-markdown-css/5.5.1/github-markdown-dark.css'
                : 'https://cdnjs.cloudflare.com/ajax/libs/github-markdown-css/5.5.1/github-markdown-light.css';
              document.head.appendChild(link);
            } catch (e) {}
          })();
        </script>

        <style>
          .markdown-body {
            box-sizing: border-box;
            min-width: 200px;
            max-width: 980px;
            margin: 0 auto;

            padding: 45px;

            background-color: transparent;
          }
        
          @media (max-width: 767px) {
            .markdown-body {
              padding: 15px;
            }
          }
        </style>

        <script>
          // check to hide instructions section
          document.addEventListener('DOMContentLoaded', function () {
            try {
              var params = new URLSearchParams(window.location.search);
              var shouldHide = /^(1|true|yes)$/i.test((params.get('hideInstructions') || '').trim());
              if (!shouldHide) return;

              var container = document.querySelector('article.markdown-body');
              if (!container) return;

              var h1s = container.querySelectorAll('h1');
              var target = null;
              for (var i = 0; i < h1s.length; i++) {
                var txt = (h1s[i].textContent || h1s[i].innerText || '').trim().toLowerCase();
                if (txt === 'instructions') { target = h1s[i]; break; }
              }
              if (target) {
                var el = target.nextElementSibling;
                while (el && el.tagName !== 'H2') {
                  el.style.display = 'none';
                  el = el.nextElementSibling;
                }
              }

              // Special handling for transaction_fraud: hide the entire "Installation Note for Queries" section
              var solutionId = (document.body && document.body.getAttribute('data-solution-id')) || '';
              if (solutionId === 'transaction_fraud') {
                var h2s = container.querySelectorAll('h2');
                for (var j = 0; j < h2s.length; j++) {
                  var h2txt = (h2s[j].textContent || h2s[j].innerText || '').trim().toLowerCase();
                  if (h2txt === 'installation note for queries') {
                    var h2 = h2s[j];
                    h2.style.display = 'none';
                    var sib = h2.nextElementSibling;
                    while (sib && sib.tagName !== 'H2') {
                      sib.style.display = 'none';
                      sib = sib.nextElementSibling;
                    }
                    break;
                  }
                }
              }
            } catch (e) {}
          });
        </script>
      </head>

      <!-- ADDED (from dev): used by the hide logic above -->
      <body data-solution-id="${solutionId}">
        <article class="markdown-body">
          ${htmlContent}
        </article>
      </body>
    </html>
  `;

  return htmlTemplate;
}
