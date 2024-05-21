import datetime
import random

from collections import defaultdict
from csv import DictWriter

from scipy.stats import truncnorm
import numpy as np

def generate_product_pool(products, cluster_size, min_fraction=5, max_fraction=10):
    return random.sample(products, random.randrange(cluster_size//max_fraction, cluster_size//min_fraction))

class ValueGenerator:
    def __init__(self, mean:float, range:float, std_frac:float=0.2, as_int:bool=False):
        self.low = mean-range
        self.upp = mean+range
        self.mean = mean
        self.std = range * std_frac
        self.as_int = as_int

    def generate(self, size:int, single_value:bool=False):
        # scale=self.std
        values = truncnorm.rvs((self.low - self.mean) / self.std, (self.upp - self.mean) / self.std, loc=self.mean, scale=self.std, size=size)
        # values = np.random.truncated_normal(mean=self.mean, std=self.std, low=self.low, upp=self.upp, size=size)
        if self.as_int == True:
            values = np.round(values).astype(int)
        return values[0] if single_value == True else values

    def generate_single(self):
        return self.generate(1, True)

def generate_datasets():
    product_count_per_category = ValueGenerator(8, 3, as_int=True)

    product_categories = (
        ("Top","Shirt"),
        ("Top","Jacket"),
        ("Bottom","Pants"),
        ("Bottom","Skirt"),
        ("Shoes","Boots"),
        ("Shoes","Sandals"),
        ("Shoes","Sneakers"),
        ("Dress","Strapless"),
        ("Dress","Sundress"),
    )
    leaf_product_categories = [
        "Shirt",
        "Jacket",
        "Pants",
        "Skirt",
        "Boots",
        "Sandals",
        "Sneakers",
        "Strapless",
        "Sundress",
    ]

    product_colors = [
        "Blue",
        "Red",
        "Yellow",
        "White",
        "Green",
        "Orange",
    ]
    product_styles = [
        "Tight-Fitting",
        "Loose-Fitting",
        "Flamboyant",
        "Striped",
        "Polka-Dotted",
    ]
    products = []

    start_timestamp = datetime.datetime(2017, 5, 17)
    end_timestamp = datetime.datetime(2020, 5, 17)

    num_customer_clusters = 10
    cluster_size_generator = ValueGenerator(50, 40, as_int=True)
    age_range_generator = ValueGenerator(3, 2, as_int=True)
    age_limits = (19, 75)
    purchase_num_generator = ValueGenerator(15, 12, as_int=True)
    customer_styles = [
        "Chic",
        "Elegant",
        "Academic",
        "Casual",
        "Artsy",
        "Preppy",
        "Classic",
        "Minimalist",
        "Athleisure",
        "Business",
    ]
    customers = []

    purchase_timerange = (0, 1)

    for product_category in leaf_product_categories:
        # generate products per category
        product_count = product_count_per_category.generate_single()
        for i in range(product_count):
            products.append({
                    "product_id":f"{product_category}_{i}",
                    "color":random.choice(product_colors),
                    "style":random.choice(product_styles),
                    "product_category":product_category
            })

    products_by_color = defaultdict(list)
    products_by_style = defaultdict(list)
    for product in products:
        products_by_color[product["color"]].append(product)
        products_by_style[product["style"]].append(product)

    for i in range(num_customer_clusters):
        # generate cluster within size range
        cluster_size = cluster_size_generator.generate_single()

        traits = ["age", "style"]
        # pick a number of purchases they have in common out of some total number of purchases
        shared_customer_traits = random.sample(traits, random.randint(1, 2))

        # generate ages
        # linked or not linked
        cluster_ages = []
        if "age" in shared_customer_traits:
            mean_age = random.randint(*age_limits)
            #print("mean age:", mean_age)
            age_cluster_range = age_range_generator.generate_single()
            #print("range:", age_cluster_range)
            cluster_ages = ValueGenerator(mean_age, age_cluster_range, as_int=True).generate(cluster_size)
            #print("ages:", cluster_ages)
        else:
            cluster_ages = np.random.randint(*age_limits, cluster_size)

        # generate styles
        distribution = None
        cluster_styles = customer_styles
        if "style" in shared_customer_traits:
            # pick 1, 2 styles, link to customers
            cluster_styles = random.sample(customer_styles, random.randint(1, 2))

        # purchases can be random, shared, shared by color, or shared by product_style
        purchase_types = ["shared", "shared_color", "shared_style", "random"]
        purchase_distribution = np.random.rand(4)
        purchase_distribution = sorted(purchase_distribution / purchase_distribution.sum(), reverse=True)
        # generate purchases for each customer in this cluster using this distribution
        # when a customer gets linked to products shared within their cluster, pull from this pool
        shared_purchase_pool = generate_product_pool(products, cluster_size)
        shared_color_purchase_pool = sum([
            generate_product_pool(products_by_color[color], cluster_size)
            for color in random.sample(product_colors, random.randint(1,2))
            if len(products_by_color[color]) > 0
        ], [])
        shared_style_purchase_pool = sum([
            generate_product_pool(products_by_style[style], cluster_size)
            for style in random.sample(product_styles, random.randint(1,2))
            if len(products_by_style[style]) > 0
        ], [])
        purchase_pools = {
            "shared":shared_purchase_pool,
            "shared_color":shared_color_purchase_pool,
            "shared_style":shared_style_purchase_pool,
            "random": products,
        }

        for customer_idx in range(cluster_size):
            num_purchases = purchase_num_generator.generate_single()
            purchases = np.random.choice(purchase_types, num_purchases, purchase_distribution)
            num_styles = random.randint(0,min(2, len(cluster_styles)))
            customers.append({
                "customer_id":f"{i}_{customer_idx}",
                "age":cluster_ages[customer_idx],
                "styles":random.sample(cluster_styles, num_styles),
                "purchases":[random.choice(purchase_pools[purchase_type]) for purchase_type in purchases],
            })


    fieldnames = ["product_category_parent", "product_subcategory"]
    with open("product_categories.csv", "w") as write_file:
        writer = DictWriter(write_file, fieldnames)
        writer.writeheader()
        for product_category_parent, product_subcategory in product_categories:
            writer.writerow({
                "product_category_parent":product_category_parent,
                "product_subcategory":product_subcategory
            })

    fieldnames = ["product_id", "color", "style", "product_category"]
    with open("products.csv", "w") as write_file:
        writer = DictWriter(write_file, fieldnames)
        writer.writeheader()
        for product in products:
            writer.writerow(product)

    fieldnames = ["customer_id", "age"]
    with open("customers.csv", "w") as write_file:
        writer = DictWriter(write_file, fieldnames)
        writer.writeheader()
        for customer in customers:
            writer.writerow({
                "customer_id":customer["customer_id"],
                "age":customer["age"],
            })

    fieldnames = ["customer_id", "style"]
    with open("customer_styles.csv", "w") as write_file:
        writer = DictWriter(write_file, fieldnames)
        writer.writeheader()
        for customer in customers:
            for style in customer["styles"]:
                writer.writerow({
                    "customer_id":customer["customer_id"],
                    "style":style,
                })

    fieldnames = ["customer_id", "product_id", "timestamp"]
    with open("customer_purchases.csv", "w") as write_file:
        writer = DictWriter(write_file, fieldnames)
        writer.writeheader()
        for customer in customers:
            random_timestamps = np.random.randint(start_timestamp.timestamp(), end_timestamp.timestamp(), size=len(customer["purchases"]))
            purchase_timestamps = [datetime.datetime.fromtimestamp(ts).strftime('%Y-%m-%d') for ts in random_timestamps]
            for i,product in enumerate(customer["purchases"]):
                # TODO increment timestamp
                writer.writerow({
                    "customer_id":customer["customer_id"],
                    "product_id":product["product_id"],
                    "timestamp":purchase_timestamps[i],
                })

if __name__ == "__main__":
    generate_datasets()
