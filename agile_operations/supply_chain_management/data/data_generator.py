import random

from collections import defaultdict
from csv import DictWriter
from pprint import pprint

import numpy as np

def round_to_nearest(num, base=5):
    return round(num / base) * base

def generate_producers(producer_count_range, producer_set, nation_set, is_plant:bool):
	# pick from existing plants
	# get amount to generate
	amount = random.randint(*producer_count_range)
	amount_to_create = max(amount, amount-len(producer_set))
	amount_to_pick = random.randint(0, amount-amount_to_create)
	amount_to_create = amount - amount_to_pick
	filtered_producers = set([p for p in producer_set if p.nation in nation_set])
	picked_producers = set(np.random.choice(list(filtered_producers), size=amount_to_pick, replace=False))
	for i in range(amount_to_create):
		nation = np.random.choice(list(nation_set))
		nation_producer_set = nation.plants if is_plant is True else nation.suppliers
		producer = Producer(f"{nation.name}_{len(nation_producer_set)}", nation)
		picked_producers.add(producer)
		producer_set.add(producer)
		nation_producer_set.add(producer)
	return picked_producers

def pick_nation(default_nation, percentage_change, nation_map):
	if random.random() > percentage_change or len(nation_map[default_nation]) == 0:
		purchase_nation = random.choice(list(nation_map.keys()))
	return default_nation

"""
class Material:
	def __init__(self):
		self.ingoing_map = set()
		self.outgoing_count = 0
		self.suppliers = set()
		self.plants = set()
"""

class Producer:
	def __init__(self, producer_id, nation):
		self.producer_id = producer_id
		self.nation = nation
	def __hash__(self):
	      return hash(self.producer_id)

class Nation:
	def __init__(self, name):
		self.name = name
		self.plants = set()
		self.suppliers = set()
	def __hash__(self):
	      return hash(self.name)

class BOMInput:
	def __init__(self, material, quantity):
		self.material = material
		self.quantity = quantity

class BOM:
	def __init__(self,
	output_material,
	output_quantity:int,
	process_time:int,
	plant:Producer,
	input_quantity_range:tuple,
	input_materials:set):
		self.bom_id = f"{material_to_id[output_material]}_{plant.producer_id}" # str(output_material)
		self.output_material = output_material
		self.output_quantity = output_quantity
		self.process_time = process_time
		self.plant = plant
		self.inputs = list()
		for input_material in input_materials:
			self.inputs.append(BOMInput(input_material, random.randint(*input_quantity_range)))

	def __hash__(self):
		return hash((self.output_material, self.plant))

class SFCMaterial:
	def __init__(self, material_id, bom, sales_multiplier):
		self.material_id = f"{bom.bom_id}_{material_id}"
		self.bom = bom
		self.material = bom.output_material
		self.quantity = bom.output_quantity * sales_multiplier
		self.sales_multiplier = sales_multiplier

class SFCAssembly:
	def __init__(self, output_material):
		self.bom = output_material.bom
		self.output_material = output_material
		self.inputs = list()
		self.timestamp = ""

class SalesOrderItem:
	def __init__(self, item_id, quantity, sfc_material, sales_order_id):
		self.item_id = item_id
		self.sales_order_id = sales_order_id
		self.quantity = quantity
		self.sfc_material = sfc_material

class LineNumber:
	def __init__(self, material, quantity, purchase_order, supplier):
		self.quantity = quantity
		self.purchase_order = purchase_order
		self.material = material
		self.supplier = supplier
		self.timestamp = ""

# Generate 100 points in a 10x10 square
x_dim = 50
y_dim = 50
num_points = 50
row_sample_range = (2, 10)
neighbor_count_range = (2, 10)
std_dev = [5, 5]

material_to_id = dict()


# maps y coordinate to set of tuples
all_mats = set()
row_map = defaultdict(set)
# maps tuple to set of tuples
ingoing_map = defaultdict(set)
outgoing_map = defaultdict(int)
for i in range(y_dim):
	inner_points = np.random.choice(np.arange(x_dim), size=random.randint(*row_sample_range), replace=False) 
	for x_p in inner_points:
		row_map[i].add((x_p, i))
	for p in row_map[i]:
		all_mats.add(p)
		if p not in material_to_id:
			material_to_id[p] = f"mat_{len(material_to_id)}"
		other_points = np.random.normal(loc=p, scale=std_dev, size=(random.randint(*neighbor_count_range),2)).astype(int)
		for other_p in other_points:
			other_p = tuple(other_p)
			all_mats.add(other_p)
			if other_p not in material_to_id:
				material_to_id[other_p] = f"mat_{len(material_to_id)}"
			if other_p[1] > i or (other_p[1] == i and other_p[0] > p[0]):
				ingoing_map[other_p].add(p)
				outgoing_map[p] += 1
			else:
				ingoing_map[p].add(other_p)
				outgoing_map[other_p] += 1

plant_set = set()
plant_count_range = (1, 3)
additive_plant_count_range = (0,2)
supplier_set = set()
supplier_count_range = (1, 5)
nation_set = {Nation("China")} # TODO: generate
bom_set = set()
material_quantity_range = (1, 20)
material_process_time_range = (1, 10)
material_to_bom = defaultdict(set)

# map of material to set of plants
material_to_plants = defaultdict(set)
material_to_suppliers = defaultdict(set)
# map of plant to nation
material_queue = [mat for mat in all_mats if outgoing_map[mat] == 0]
finished_goods = set(material_queue) | row_map[y_dim-2] | row_map[y_dim-1]

material_queue = list(material_queue)
# when generating something, pull randomly or generate new one
while len(material_queue) > 0:
	material = material_queue.pop()

	material_to_plants[material] |= generate_producers(
		plant_count_range if len(material_to_plants[material]) == 0 else additive_plant_count_range,
		plant_set, nation_set, True)
	if len(ingoing_map[material]) > 0:
		# if plants empty, generate new plants or add a couple new ones
		for plant in material_to_plants[material]:
			bom = BOM(
				material,
				random.randint(*material_quantity_range),
				random.randint(*material_process_time_range),
				plant,
				material_quantity_range,
				ingoing_map[material])
			bom_set.add(bom)
			material_to_bom[material].add(bom)
		# NOTE: the direction of these loops could be reversed to prevent 2 loops through the plants
		for input_material in ingoing_map[material]:
			outgoing_map[input_material] -= 1
			# pass plants. some chance of nothing, some chance of mutation, some chance of dropout
			for plant in material_to_plants[material]:
				plant_event = np.random.choice(["dropout", "mutate", "pass"], p=[0.25, 0.25, 0.50])
				if plant_event == "pass":
					material_to_plants[input_material].add(plant)
				elif plant_event == "mutate":
					material_to_plants[input_material].add(generate_producers((1,1), plant_set, {plant.nation}, True).pop())
			if outgoing_map[input_material] <= 0:
				material_queue.append(input_material)
	else:
		nations = set()
		for plant in material_to_plants[material]:
			nations.add(plant.nation)
		# for each nation, generate 1-3 suppliers
		nations = np.random.choice(list(nations), size=random.randint(1, len(nations)), replace=False)
		for nation in nations:
			material_to_suppliers[material] = generate_producers(supplier_count_range, supplier_set, {nation,}, False)

num_customer_nations = 10
customer_count_range = (5, 10)
sales_order_count_range = (1, 10)
sales_order_item_count_range = (1, 3)
domestic_customer_percent = 0.75
domestic_supplier_percent = 0.75
domestic_bom_percent = 0.75
sales_multiplier_range = (1, 5)

sfc_materials = list()
sfc_assemblies = list()
line_numbers = list()
sales_order_items = list()
customer_to_nation = dict()
sales_order_to_customer = dict()

nation_to_supplier = defaultdict(set)
for nation in nation_set:
	nation_to_supplier[nation] = nation.suppliers

# nation_to_fg = defaultdict(set)
nation_to_bom = defaultdict(set)
nation_to_fg_bom = defaultdict(set)
# get percentage of fgs in each nation
nation_probs = defaultdict(int)
for bom in bom_set:
	if bom.output_material in finished_goods:
		nation_probs[bom.plant.nation] += 1
		# nation_to_fg[bom.plant.nation].add(bom.output_material)
		nation_to_fg_bom[bom.plant.nation].add(bom)
	nation_to_bom[bom.plant.nation].add(bom)
fg_nations = nation_to_fg_bom.keys()
nations, probs = zip(*nation_probs.items())
probs = np.array(probs) / np.sum(probs)
customer_nations = np.random.choice(nations, size=max(len(nations), num_customer_nations), p=probs)
# for each customer, generate sales orders
for nation in customer_nations:
	for i in range(random.randint(*customer_count_range)):
		customer_id = f"{nation.name}_{i}"
		customer_to_nation[customer_id] = nation
		for j in range(random.randint(*sales_order_count_range)):
			sales_order_id = f"{customer_id}_{j}"
			sales_order_to_customer[sales_order_id] = customer_id
			for k in range(random.randint(*sales_order_item_count_range)):
				purchase_nation = pick_nation(nation, domestic_customer_percent, nation_to_fg_bom)
				sales_multiplier = random.randint(*sales_multiplier_range)
				bom = random.choice(list(nation_to_bom[purchase_nation]))
				sfc_material = SFCMaterial(len(sfc_materials), bom, sales_multiplier)
				sfc_materials.append(sfc_material)
				sales_order_items.append(SalesOrderItem(f"{sales_order_id}_{len(sales_order_items)}", sfc_material.quantity, sfc_material, sales_order_id))
				material_queue = [sfc_material]
				while len(material_queue) > 0:
					output_material = material_queue.pop(0)
					# make assembly
					sfc_assembly = SFCAssembly(output_material)
					# iterate over children of bom and add sfc materials to queue and as inputs to assembly
					for bom_input in sfc_assembly.bom.inputs:
						if len(material_to_suppliers[bom_input.material]) > 0:
							suppliers = [supplier for supplier in material_to_suppliers[bom_input.material] if supplier.nation == output_material.bom.plant.nation]
							if len(suppliers) == 0:
								suppliers = list(material_to_suppliers[bom_input.material])
							supplier = random.choice(suppliers)
							temp_bom = BOM(bom_input.material, 1, 1, supplier, (1,1), [])
							input_sfc_material = SFCMaterial(
								len(sfc_materials), temp_bom, output_material.sales_multiplier)
							# generate line number of quantity * output_material.sales_multiplier
							line_numbers.append(LineNumber(
								input_sfc_material,
								input_sfc_material.quantity,
								str(len(line_numbers)),
								supplier))
							sfc_assembly.inputs.append(BOMInput(input_sfc_material, input_sfc_material.quantity))
						elif len(material_to_bom[bom_input.material]) > 0:
							bom_list = None
							nation = output_material.bom.plant.nation
							if len(material_to_bom[bom_input.material]) > 0:
								bom_list = [bom for bom in material_to_bom[bom_input.material] if bom.plant.nation == output_material.bom.plant.nation]
								if len(bom_list) == 0:
									bom_list = list(material_to_bom[bom_input.material])
							bom_choice = random.choice(bom_list)
							input_sfc_material = SFCMaterial(
								len(sfc_materials), bom_choice, output_material.sales_multiplier)
							sfc_materials.append(input_sfc_material)
							sfc_assembly.inputs.append(BOMInput(input_sfc_material, bom_input.quantity * output_material.sales_multiplier))
							material_queue.append(input_sfc_material)
					sfc_assemblies.append(sfc_assembly)

data_prefix = "scm_demo_"

# nation, nation - supplier, nation - plant
with (
open(f"{data_prefix}nation_verts.csv", "w") as nation_verts,
open(f"{data_prefix}plant_verts.csv", "w") as plant_verts,
open(f"{data_prefix}supplier_verts.csv", "w") as supplier_verts):
	nation_verts_writer = DictWriter(nation_verts, ["nation"])
	nation_verts_writer.writeheader()
	plant_verts_writer = DictWriter(plant_verts, ["plant", "nation"])
	plant_verts_writer.writeheader()
	supplier_verts_writer = DictWriter(supplier_verts, ["supplier", "nation"])
	supplier_verts_writer.writeheader()
	for nation in nation_set:
		nation_verts_writer.writerow({"nation":nation.name})
		for plant in nation.plants:
			plant_verts_writer.writerow({"plant":plant.producer_id, "nation":nation.name})
		for supplier in nation.suppliers:
			supplier_verts_writer.writerow({"supplier":supplier.producer_id, "nation":nation.name})

with (
open(f"{data_prefix}bom_verts.csv", "w") as bom_verts,
open(f"{data_prefix}bom_edges.csv", "w") as bom_edges
):
	bom_verts_writer = DictWriter(bom_verts, ["BOM", "output_material", "output_quantity", "process_time", "plant"])
	bom_verts_writer.writeheader()
	bom_edges_writer = DictWriter(bom_edges, ["BOM", "material", "quantity"])
	bom_edges_writer.writeheader()
	for bom in bom_set:
		bom_verts_writer.writerow({
			"BOM":bom.bom_id,
			"output_material": material_to_id[bom.output_material],# str(bom.output_material),
			"output_quantity":bom.output_quantity,
			"process_time":bom.process_time,
			"plant":bom.plant.producer_id})
		for bom_input in bom.inputs:
			bom_edges_writer.writerow({
				"BOM":bom.bom_id,
				"material": material_to_id[bom_input.material], # str(bom_input.material),
				"quantity":bom_input.quantity})

with open(f"{data_prefix}material_verts.csv", "w") as material_verts:
	material_verts_writer = DictWriter(material_verts, ["material", "is_product"])
	material_verts_writer.writeheader()
	for material in all_mats:
		material_verts_writer.writerow({
			"material": material_to_id[material], # str(material),
			"is_product":material in finished_goods})

with open(f"{data_prefix}material_supplier_edges.csv", "w") as material_supplier_edges:
	material_supplier_edges_writer = DictWriter(material_supplier_edges, ["material", "supplier"])
	material_supplier_edges_writer.writeheader()
	for material, supplier_set in material_to_suppliers.items():
		for supplier in supplier_set:
			material_supplier_edges_writer.writerow({
				"material": material_to_id[material], # str(material),
				"supplier":supplier.producer_id})

with (
open(f"{data_prefix}customer_verts.csv", "w") as customer_verts,
open(f"{data_prefix}sales_order_verts.csv", "w") as sales_order_verts,
open(f"{data_prefix}sales_order_item_verts.csv", "w") as sales_order_item_verts
):
	customer_verts_writer = DictWriter(customer_verts, ["customer_id", "nation"])
	customer_verts_writer.writeheader()
	sales_order_verts_writer = DictWriter(sales_order_verts, ["sales_order_id", "customer_id"])
	sales_order_verts_writer.writeheader()
	sales_order_item_verts_writer = DictWriter(sales_order_item_verts, ["sales_order_item_id", "sales_order_id", "sfc_material_id", "quantity"])
	sales_order_item_verts_writer.writeheader()
	for (customer_id, nation) in customer_to_nation.items():
		customer_verts_writer.writerow({"customer_id":customer_id, "nation":nation.name})
	for (sales_order_id, customer_id) in sales_order_to_customer.items():
		sales_order_verts_writer.writerow({"sales_order_id": sales_order_id, "customer_id":customer_id})
	for sales_order_item in sales_order_items:
		sales_order_item_verts_writer.writerow({
            "sales_order_item_id":sales_order_item.item_id,
            "sales_order_id":sales_order_item.sales_order_id,
            "sfc_material_id":sales_order_item.sfc_material.material_id,
            "quantity":sales_order_item.quantity})

with open(f"{data_prefix}sfc_material_verts.csv", "w") as sfc_material_verts:
	sfc_material_verts_writer = DictWriter(sfc_material_verts, ["sfc_material_id", "quantity", "material"])
	sfc_material_verts_writer.writeheader()
	for sfc_material in sfc_materials:
		sfc_material_verts_writer.writerow({
			"sfc_material_id":sfc_material.material_id,
			"quantity":sfc_material.quantity,
			"material": material_to_id[sfc_material.material] # str(sfc_material.material)
		})

with open(f"{data_prefix}sfc_assembly_verts.csv", "w") as sfc_assembly_verts, open(f"{data_prefix}sfc_assembly_edges.csv", "w") as sfc_assembly_edges:
    sfc_assembly_verts_writer = DictWriter(sfc_assembly_verts, ["sfc_assembly_id", "output_sfc_material_id", "BOM"])
    sfc_assembly_verts_writer.writeheader()
    sfc_assembly_edges_writer = DictWriter(sfc_assembly_edges, ["sfc_assembly_id", "input_sfc_material_id", "quantity"])
    sfc_assembly_edges_writer.writeheader()
    for sfc_assembly in sfc_assemblies:
        sfc_assembly_verts_writer.writerow({
            "sfc_assembly_id":sfc_assembly.output_material.material_id,
			"output_sfc_material_id":sfc_assembly.output_material.material_id,
			"BOM":sfc_assembly.bom.bom_id})
        for assembly_input in sfc_assembly.inputs:
            sfc_assembly_edges_writer.writerow({
				"sfc_assembly_id":sfc_assembly.output_material.material_id,
				"input_sfc_material_id":assembly_input.material.material_id,
				"quantity":assembly_input.quantity
			})

with open(f"{data_prefix}line_number_verts.csv", "w") as line_number_verts:
	line_number_verts_writer = DictWriter(line_number_verts, [
		"line_number_id", "purchase_order_id", "supplier_id", "sfc_material_id", "quantity"])
	line_number_verts_writer.writeheader()
	for line_number in line_numbers:
		line_number_verts_writer.writerow({
			"line_number_id":f"{line_number.material.material_id}_{line_number.purchase_order}",
			"purchase_order_id":line_number.purchase_order,
			"supplier_id":line_number.supplier.producer_id,
			"sfc_material_id":line_number.material.material_id,
			"quantity":line_number.quantity
		})
