# -*- coding: utf-8-*-
#from gantt import GANTT_TASKS
#from gantt import GANTT_DEPENDENCIES

def qube_jobs():
	import csv
	f = open(r'qube_jobs.csv', 'rt')
	reader = csv.reader(f)

	rows = [row for row in reader]
	headers = rows[0]
	data = []
	for row in rows[1:]:
		data.append(dict(zip(rows[0], row)))

	# huh? dictionary update sequence element #0 has length 15; 2 is required
	#data2 = [dict(zip(rows[0], row) for row in rows[1:])]
	return data


if __name__=='__main__':
	x = qube_jobs()

GANTT_TASKS = [
  {
    "ID": 7,
    "Title": "Make Shit Fly",
    "ParentID": None,
    "OrderID": 0,
    "Start": "/Date(1401667200000)/",
    "End": "/Date(1405123200000)/",
    "PercentComplete": 0.43,
    "Summary": True,
    "Expanded": True
  },
  {
    "ID": 11,
    "Title": "Suck Eggs",
    "ParentID": 7,
    "OrderID": 1,
    "Start": "/Date(1401667200000)/",
    "End": "/Date(1402099200000)/",
    "PercentComplete": 0.43,
    "Summary": True,
    "Expanded": True
  },
  {
    "ID": 12,
    "Title": "Design",
    "ParentID": 7,
    "OrderID": 2,
    "Start": "/Date(1402272000000)/",
    "End": "/Date(1402704000000)/",
    "PercentComplete": 0.60,
    "Summary": True,
    "Expanded": True
  },
  {
    "ID": 13,
    "Title": "Implementation",
    "ParentID": 7,
    "OrderID": 3,
    "Start": "/Date(1402444800000)/",
    "End": "/Date(1404259200000)/",
    "PercentComplete": 0.77,
    "Summary": True,
    "Expanded": True
  },
  {
    "ID": 14,
    "Title": "Testing",
    "ParentID": 7,
    "OrderID": 4,
    "Start": "/Date(1404086400000)/",
    "End": "/Date(1404518400000)/",
    "PercentComplete": 0.52,
    "Summary": True,
    "Expanded": True
  },
  {
    "ID": 17,
    "Title": "Release",
    "ParentID": 7,
    "OrderID": 7,
    "Start": "/Date(1405123200000)/",
    "End": "/Date(1405123200000)/",
    "PercentComplete": 0.00,
    "Summary": False,
    "Expanded": True
  },
  {
    "ID": 18,
    "Title": "Project Kickoff",
    "ParentID": 7,
    "OrderID": 0,
    "Start": "/Date(1401667200000)/",
    "End": "/Date(1401667200000)/",
    "PercentComplete": 0.23,
    "Summary": False,
    "Expanded": True
  },
  {
    "ID": 19,
    "Title": "Suck a duck",
    "ParentID": 11,
    "OrderID": 0,
    "Start": "/Date(1401667200000)/",
    "End": "/Date(1401840000000)/",
    "PercentComplete": 0.25,
    "Summary": False,
    "Expanded": True
  },
  {
    "ID": 20,
    "Title": "Implement thingamaboob",
    "ParentID": 11,
    "OrderID": 1,
    "Start": "/Date(1401667200000)/",
    "End": "/Date(1401840000000)/",
    "PercentComplete": 0.82,
    "Summary": False,
    "Expanded": True
  },
  {
    "ID": 22,
    "Title": "UI Design",
    "ParentID": 12,
    "OrderID": 0,
    "Start": "/Date(1402272000000)/",
    "End": "/Date(1402444800000)/",
    "PercentComplete": 0.56,
    "Summary": False,
    "Expanded": True
  },
  {
    "ID": 23,
    "Title": "HTML Prototype",
    "ParentID": 12,
    "OrderID": 1,
    "Start": "/Date(1402444800000)/",
    "End": "/Date(1402704000000)/",
    "PercentComplete": 0.64,
    "Summary": False,
    "Expanded": True
  },
  {
    "ID": 24,
    "Title": "Prototype",
    "ParentID": 13,
    "OrderID": 0,
    "Start": "/Date(1402444800000)/",
    "End": "/Date(1402963200000)/",
    "PercentComplete": 0.77,
    "Summary": False,
    "Expanded": True
  },
  {
    "ID": 26,
    "Title": "Architecture",
    "ParentID": 13,
    "OrderID": 1,
    "Start": "/Date(1402963200000)/",
    "End": "/Date(1403049600000)/",
    "PercentComplete": 0.82,
    "Summary": False,
    "Expanded": True
  },
  {
    "ID": 27,
    "Title": "Data Layer",
    "ParentID": 13,
    "OrderID": 2,
    "Start": "/Date(1403049600000)/",
    "End": "/Date(1403568000000)/",
    "PercentComplete": 1.00,
    "Summary": False,
    "Expanded": True
  },
  {
    "ID": 28,
    "Title": "Unit Tests",
    "ParentID": 13,
    "OrderID": 4,
    "Start": "/Date(1403049600000)/",
    "End": "/Date(1403827200000)/",
    "PercentComplete": 0.68,
    "Summary": False,
    "Expanded": True
  },
  {
    "ID": 29,
    "Title": "UI and Interaction",
    "ParentID": 13,
    "OrderID": 3,
    "Start": "/Date(1403827200000)/",
    "End": "/Date(1404259200000)/",
    "PercentComplete": 0.60,
    "Summary": False,
    "Expanded": True
  },
  {
    "ID": 30,
    "Title": "Documentation",
    "ParentID": 7,
    "OrderID": 5,
    "Start": "/Date(1403481600000)/",
    "End": "/Date(1404518400000)/",
    "PercentComplete": 0.14,
    "Summary": True,
    "Expanded": True
  },
  {
    "ID": 31,
    "Title": "Demos",
    "ParentID": 7,
    "OrderID": 6,
    "Start": "/Date(1404086400000)/",
    "End": "/Date(1405123200000)/",
    "PercentComplete": 0.82,
    "Summary": True,
    "Expanded": False
  },
  {
    "ID": 32,
    "Title": "Integration Testing",
    "ParentID": 14,
    "OrderID": 0,
    "Start": "/Date(1404086400000)/",
    "End": "/Date(1404518400000)/",
    "PercentComplete": 0.94,
    "Summary": False,
    "Expanded": True
  },
  {
    "ID": 33,
    "Title": "Load Testing",
    "ParentID": 14,
    "OrderID": 1,
    "Start": "/Date(1404086400000)/",
    "End": "/Date(1404518400000)/",
    "PercentComplete": 0.10,
    "Summary": False,
    "Expanded": True
  },
  {
    "ID": 34,
    "Title": "Structure",
    "ParentID": 30,
    "OrderID": 0,
    "Start": "/Date(1403481600000)/",
    "End": "/Date(1403740800000)/",
    "PercentComplete": 0.28,
    "Summary": False,
    "Expanded": True
  },
  {
    "ID": 35,
    "Title": "Articles",
    "ParentID": 30,
    "OrderID": 1,
    "Start": "/Date(1403740800000)/",
    "End": "/Date(1404518400000)/",
    "PercentComplete": 0.00,
    "Summary": False,
    "Expanded": True
  },
  {
    "ID": 36,
    "Title": "Structure",
    "ParentID": 31,
    "OrderID": 0,
    "Start": "/Date(1404086400000)/",
    "End": "/Date(1404259200000)/",
    "PercentComplete": 0.94,
    "Summary": False,
    "Expanded": True
  },
  {
    "ID": 37,
    "Title": "Design",
    "ParentID": 31,
    "OrderID": 1,
    "Start": "/Date(1404259200000)/",
    "End": "/Date(1404518400000)/",
    "PercentComplete": 0.80,
    "Summary": False,
    "Expanded": True
  },
  {
    "ID": 38,
    "Title": "Demos",
    "ParentID": 31,
    "OrderID": 2,
    "Start": "/Date(1404345600000)/",
    "End": "/Date(1405123200000)/",
    "PercentComplete": 0.72,
    "Summary": False,
    "Expanded": True
  },
  {
    "ID": 39,
    "Title": "Functional and Technical Specification",
    "ParentID": 11,
    "OrderID": 2,
    "Start": "/Date(1401840000000)/",
    "End": "/Date(1402099200000)/",
    "PercentComplete": 0.23,
    "Summary": False,
    "Expanded": True
  }
]

GANTT_DEPENDENCIES = [
  {
    "ID": 528,
    "PredecessorID": 18,
    "SuccessorID": 19,
    "Type": 1
  },
  {
    "ID": 533,
    "PredecessorID": 22,
    "SuccessorID": 23,
    "Type": 1
  },
  {
    "ID": 534,
    "PredecessorID": 23,
    "SuccessorID": 24,
    "Type": 1
  },
  {
    "ID": 535,
    "PredecessorID": 24,
    "SuccessorID": 26,
    "Type": 1
  },
  {
    "ID": 536,
    "PredecessorID": 26,
    "SuccessorID": 27,
    "Type": 1
  },
  {
    "ID": 537,
    "PredecessorID": 26,
    "SuccessorID": 28,
    "Type": 1
  },
  {
    "ID": 538,
    "PredecessorID": 27,
    "SuccessorID": 29,
    "Type": 1
  },
  {
    "ID": 539,
    "PredecessorID": 28,
    "SuccessorID": 29,
    "Type": 0
  },
  {
    "ID": 540,
    "PredecessorID": 29,
    "SuccessorID": 32,
    "Type": 1
  },
  {
    "ID": 541,
    "PredecessorID": 29,
    "SuccessorID": 33,
    "Type": 1
  },
  {
    "ID": 543,
    "PredecessorID": 29,
    "SuccessorID": 36,
    "Type": 1
  },
  {
    "ID": 544,
    "PredecessorID": 34,
    "SuccessorID": 35,
    "Type": 1
  },
  {
    "ID": 545,
    "PredecessorID": 32,
    "SuccessorID": 33,
    "Type": 0
  },
  {
    "ID": 546,
    "PredecessorID": 33,
    "SuccessorID": 17,
    "Type": 1
  },
  {
    "ID": 547,
    "PredecessorID": 35,
    "SuccessorID": 17,
    "Type": 1
  },
  {
    "ID": 548,
    "PredecessorID": 38,
    "SuccessorID": 17,
    "Type": 1
  },
  {
    "ID": 549,
    "PredecessorID": 36,
    "SuccessorID": 37,
    "Type": 1
  },
  {
    "ID": 550,
    "PredecessorID": 37,
    "SuccessorID": 38,
    "Type": 1
  },
  {
    "ID": 551,
    "PredecessorID": 13,
    "SuccessorID": 29,
    "Type": 0
  },
  {
    "ID": 553,
    "PredecessorID": 18,
    "SuccessorID": 20,
    "Type": 1
  },
  {
    "ID": 554,
    "PredecessorID": 20,
    "SuccessorID": 39,
    "Type": 1
  },
  {
    "ID": 555,
    "PredecessorID": 19,
    "SuccessorID": 39,
    "Type": 1
  },
  {
    "ID": 556,
    "PredecessorID": 39,
    "SuccessorID": 22,
    "Type": 1
  }
]


PIVOT_PRODUCTS = [{
    'ProductID' : 1,
    'Entity' : "DRITTBALLE",
    'SupplierID' : 1,
    'CategoryID' : 1,
    'QuantityPerUnit' : "10 boxes x 20 bags",
    'Worked' : 18.0000,
    'BidDays' : 39,
    'DaysAdjust' : 0,
    'ReorderLevel' : 10,
    'Status' : False,
    'Category' : {
        'CategoryID' : 1,
        'Step' : "Beverages",
        'Description' : "Soft drinks, coffees, teas, beers, and ales"
    }
}, {
    'ProductID' : 2,
    'Entity' : "Chang",
    'SupplierID' : 1,
    'CategoryID' : 1,
    'QuantityPerUnit' : "24 - 12 oz bottles",
    'Worked' : 19.0000,
    'BidDays' : 17,
    'DaysAdjust' : 40,
    'ReorderLevel' : 25,
    'Status' : False,
    'Category' : {
        'CategoryID' : 1,
        'Step' : "Beverages",
        'Description' : "Soft drinks, coffees, teas, beers, and ales"
    }
}, {
    'ProductID' : 3,
    'Entity' : "Aniseed Syrup",
    'SupplierID' : 1,
    'CategoryID' : 2,
    'QuantityPerUnit' : "12 - 550 ml bottles",
    'Worked' : 10.0000,
    'BidDays' : 13,
    'DaysAdjust' : 70,
    'ReorderLevel' : 25,
    'Status' : False,
    'Category' : {
        'CategoryID' : 2,
        'Step' : "Condiments",
        'Description' : "Sweet and savory sauces, relishes, spreads, and seasonings"
    }
}, {
    'ProductID' : 4,
    'Entity' : "Chef Anton's Cajun Seasoning",
    'SupplierID' : 2,
    'CategoryID' : 2,
    'QuantityPerUnit' : "48 - 6 oz jars",
    'Worked' : 22.0000,
    'BidDays' : 53,
    'DaysAdjust' : 0,
    'ReorderLevel' : 0,
    'Status' : False,
    'Category' : {
        'CategoryID' : 2,
        'Step' : "Condiments",
        'Description' : "Sweet and savory sauces, relishes, spreads, and seasonings"
    }
}, {
    'ProductID' : 5,
    'Entity' : "Chef Anton's Gumbo Mix",
    'SupplierID' : 2,
    'CategoryID' : 2,
    'QuantityPerUnit' : "36 boxes",
    'Worked' : 21.3500,
    'BidDays' : 0,
    'DaysAdjust' : 0,
    'ReorderLevel' : 0,
    'Status' : True,
    'Category' : {
        'CategoryID' : 2,
        'Step' : "Condiments",
        'Description' : "Sweet and savory sauces, relishes, spreads, and seasonings"
    }
}, {
    'ProductID' : 6,
    'Entity' : "Grandma's Boysenberry Spread",
    'SupplierID' : 3,
    'CategoryID' : 2,
    'QuantityPerUnit' : "12 - 8 oz jars",
    'Worked' : 25.0000,
    'BidDays' : 120,
    'DaysAdjust' : 0,
    'ReorderLevel' : 25,
    'Status' : False,
    'Category' : {
        'CategoryID' : 2,
        'Step' : "Condiments",
        'Description' : "Sweet and savory sauces, relishes, spreads, and seasonings"
    }
}, {
    'ProductID' : 7,
    'Entity' : "Uncle Bob's Organic Dried Pears",
    'SupplierID' : 3,
    'CategoryID' : 7,
    'QuantityPerUnit' : "12 - 1 lb pkgs.",
    'Worked' : 30.0000,
    'BidDays' : 15,
    'DaysAdjust' : 0,
    'ReorderLevel' : 10,
    'Status' : False,
    'Category' : {
        'CategoryID' : 7,
        'Step' : "Produce",
        'Description' : "Dried fruit and bean curd"
    }
}, {
    'ProductID' : 8,
    'Entity' : "Northwoods Cranberry Sauce",
    'SupplierID' : 3,
    'CategoryID' : 2,
    'QuantityPerUnit' : "12 - 12 oz jars",
    'Worked' : 40.0000,
    'BidDays' : 6,
    'DaysAdjust' : 0,
    'ReorderLevel' : 0,
    'Status' : False,
    'Category' : {
        'CategoryID' : 2,
        'Step' : "Condiments",
        'Description' : "Sweet and savory sauces, relishes, spreads, and seasonings"
    }
}, {
    'ProductID' : 9,
    'Entity' : "Mishi Kobe Niku",
    'SupplierID' : 4,
    'CategoryID' : 6,
    'QuantityPerUnit' : "18 - 500 g pkgs.",
    'Worked' : 97.0000,
    'BidDays' : 29,
    'DaysAdjust' : 0,
    'ReorderLevel' : 0,
    'Status' : True,
    'Category' : {
        'CategoryID' : 6,
        'Step' : "Meat/Poultry",
        'Description' : "Prepared meats"
    }
}, {
    'ProductID' : 10,
    'Entity' : "Ikura",
    'SupplierID' : 4,
    'CategoryID' : 8,
    'QuantityPerUnit' : "12 - 200 ml jars",
    'Worked' : 31.0000,
    'BidDays' : 31,
    'DaysAdjust' : 0,
    'ReorderLevel' : 0,
    'Status' : False,
    'Category' : {
        'CategoryID' : 8,
        'Step' : "Seafood",
        'Description' : "Seaweed and fish"
    }
}, {
    'ProductID' : 11,
    'Entity' : "Queso Cabrales",
    'SupplierID' : 5,
    'CategoryID' : 4,
    'QuantityPerUnit' : "1 kg pkg.",
    'Worked' : 21.0000,
    'BidDays' : 22,
    'DaysAdjust' : 30,
    'ReorderLevel' : 30,
    'Status' : False,
    'Category' : {
        'CategoryID' : 4,
        'Step' : "Dairy Products",
        'Description' : "Cheeses"
    }
}, {
    'ProductID' : 12,
    'Entity' : "Queso Manchego La Pastora",
    'SupplierID' : 5,
    'CategoryID' : 4,
    'QuantityPerUnit' : "10 - 500 g pkgs.",
    'Worked' : 38.0000,
    'BidDays' : 86,
    'DaysAdjust' : 0,
    'ReorderLevel' : 0,
    'Status' : False,
    'Category' : {
        'CategoryID' : 4,
        'Step' : "Dairy Products",
        'Description' : "Cheeses"
    }
}, {
    'ProductID' : 13,
    'Entity' : "Konbu",
    'SupplierID' : 6,
    'CategoryID' : 8,
    'QuantityPerUnit' : "2 kg box",
    'Worked' : 6.0000,
    'BidDays' : 24,
    'DaysAdjust' : 0,
    'ReorderLevel' : 5,
    'Status' : False,
    'Category' : {
        'CategoryID' : 8,
        'Step' : "Seafood",
        'Description' : "Seaweed and fish"
    }
}, {
    'ProductID' : 14,
    'Entity' : "Tofu",
    'SupplierID' : 6,
    'CategoryID' : 7,
    'QuantityPerUnit' : "40 - 100 g pkgs.",
    'Worked' : 23.2500,
    'BidDays' : 35,
    'DaysAdjust' : 0,
    'ReorderLevel' : 0,
    'Status' : False,
    'Category' : {
        'CategoryID' : 7,
        'Step' : "Produce",
        'Description' : "Dried fruit and bean curd"
    }
}, {
    'ProductID' : 15,
    'Entity' : "Genen Shouyu",
    'SupplierID' : 6,
    'CategoryID' : 2,
    'QuantityPerUnit' : "24 - 250 ml bottles",
    'Worked' : 15.5000,
    'BidDays' : 39,
    'DaysAdjust' : 0,
    'ReorderLevel' : 5,
    'Status' : False,
    'Category' : {
        'CategoryID' : 2,
        'Step' : "Condiments",
        'Description' : "Sweet and savory sauces, relishes, spreads, and seasonings"
    }
}, {
    'ProductID' : 16,
    'Entity' : "Pavlova",
    'SupplierID' : 7,
    'CategoryID' : 3,
    'QuantityPerUnit' : "32 - 500 g boxes",
    'Worked' : 17.4500,
    'BidDays' : 29,
    'DaysAdjust' : 0,
    'ReorderLevel' : 10,
    'Status' : False,
    'Category' : {
        'CategoryID' : 3,
        'Step' : "Confections",
        'Description' : "Desserts, candies, and sweet breads"
    }
}, {
    'ProductID' : 17,
    'Entity' : "Alice Mutton",
    'SupplierID' : 7,
    'CategoryID' : 6,
    'QuantityPerUnit' : "20 - 1 kg tins",
    'Worked' : 39.0000,
    'BidDays' : 0,
    'DaysAdjust' : 0,
    'ReorderLevel' : 0,
    'Status' : True,
    'Category' : {
        'CategoryID' : 6,
        'Step' : "Meat/Poultry",
        'Description' : "Prepared meats"
    }
}, {
    'ProductID' : 18,
    'Entity' : "Carnarvon Tigers",
    'SupplierID' : 7,
    'CategoryID' : 8,
    'QuantityPerUnit' : "16 kg pkg.",
    'Worked' : 62.5000,
    'BidDays' : 42,
    'DaysAdjust' : 0,
    'ReorderLevel' : 0,
    'Status' : False,
    'Category' : {
        'CategoryID' : 8,
        'Step' : "Seafood",
        'Description' : "Seaweed and fish"
    }
}, {
    'ProductID' : 19,
    'Entity' : "Teatime Chocolate Biscuits",
    'SupplierID' : 8,
    'CategoryID' : 3,
    'QuantityPerUnit' : "10 boxes x 12 pieces",
    'Worked' : 9.2000,
    'BidDays' : 25,
    'DaysAdjust' : 0,
    'ReorderLevel' : 5,
    'Status' : False,
    'Category' : {
        'CategoryID' : 3,
        'Step' : "Confections",
        'Description' : "Desserts, candies, and sweet breads"
    }
}, {
    'ProductID' : 20,
    'Entity' : "Sir Rodney's Marmalade",
    'SupplierID' : 8,
    'CategoryID' : 3,
    'QuantityPerUnit' : "30 gift boxes",
    'Worked' : 81.0000,
    'BidDays' : 40,
    'DaysAdjust' : 0,
    'ReorderLevel' : 0,
    'Status' : False,
    'Category' : {
        'CategoryID' : 3,
        'Step' : "Confections",
        'Description' : "Desserts, candies, and sweet breads"
    }
}, {
    'ProductID' : 21,
    'Entity' : "Sir Rodney's Scones",
    'SupplierID' : 8,
    'CategoryID' : 3,
    'QuantityPerUnit' : "24 pkgs. x 4 pieces",
    'Worked' : 10.0000,
    'BidDays' : 3,
    'DaysAdjust' : 40,
    'ReorderLevel' : 5,
    'Status' : False,
    'Category' : {
        'CategoryID' : 3,
        'Step' : "Confections",
        'Description' : "Desserts, candies, and sweet breads"
    }
}, {
    'ProductID' : 22,
    'Entity' : "Gustaf's Knäckebröd",
    'SupplierID' : 9,
    'CategoryID' : 5,
    'QuantityPerUnit' : "24 - 500 g pkgs.",
    'Worked' : 21.0000,
    'BidDays' : 104,
    'DaysAdjust' : 0,
    'ReorderLevel' : 25,
    'Status' : False,
    'Category' : {
        'CategoryID' : 5,
        'Step' : "Grains/Cereals",
        'Description' : "Breads, crackers, pasta, and cereal"
    }
}, {
    'ProductID' : 23,
    'Entity' : "Tunnbröd",
    'SupplierID' : 9,
    'CategoryID' : 5,
    'QuantityPerUnit' : "12 - 250 g pkgs.",
    'Worked' : 9.0000,
    'BidDays' : 61,
    'DaysAdjust' : 0,
    'ReorderLevel' : 25,
    'Status' : False,
    'Category' : {
        'CategoryID' : 5,
        'Step' : "Grains/Cereals",
        'Description' : "Breads, crackers, pasta, and cereal"
    }
}, {
    'ProductID' : 24,
    'Entity' : "Guaraná Fantástica",
    'SupplierID' : 10,
    'CategoryID' : 1,
    'QuantityPerUnit' : "12 - 355 ml cans",
    'Worked' : 4.5000,
    'BidDays' : 20,
    'DaysAdjust' : 0,
    'ReorderLevel' : 0,
    'Status' : True,
    'Category' : {
        'CategoryID' : 1,
        'Step' : "Beverages",
        'Description' : "Soft drinks, coffees, teas, beers, and ales"
    }
}, {
    'ProductID' : 25,
    'Entity' : "NuNuCa Nuß-Nougat-Creme",
    'SupplierID' : 11,
    'CategoryID' : 3,
    'QuantityPerUnit' : "20 - 450 g glasses",
    'Worked' : 14.0000,
    'BidDays' : 76,
    'DaysAdjust' : 0,
    'ReorderLevel' : 30,
    'Status' : False,
    'Category' : {
        'CategoryID' : 3,
        'Step' : "Confections",
        'Description' : "Desserts, candies, and sweet breads"
    }
}, {
    'ProductID' : 26,
    'Entity' : "Gumbär Gummibärchen",
    'SupplierID' : 11,
    'CategoryID' : 3,
    'QuantityPerUnit' : "100 - 250 g bags",
    'Worked' : 31.2300,
    'BidDays' : 15,
    'DaysAdjust' : 0,
    'ReorderLevel' : 0,
    'Status' : False,
    'Category' : {
        'CategoryID' : 3,
        'Step' : "Confections",
        'Description' : "Desserts, candies, and sweet breads"
    }
}, {
    'ProductID' : 27,
    'Entity' : "Schoggi Schokolade",
    'SupplierID' : 11,
    'CategoryID' : 3,
    'QuantityPerUnit' : "100 - 100 g pieces",
    'Worked' : 43.9000,
    'BidDays' : 49,
    'DaysAdjust' : 0,
    'ReorderLevel' : 30,
    'Status' : False,
    'Category' : {
        'CategoryID' : 3,
        'Step' : "Confections",
        'Description' : "Desserts, candies, and sweet breads"
    }
}, {
    'ProductID' : 28,
    'Entity' : "Rössle Sauerkraut",
    'SupplierID' : 12,
    'CategoryID' : 7,
    'QuantityPerUnit' : "25 - 825 g cans",
    'Worked' : 45.6000,
    'BidDays' : 26,
    'DaysAdjust' : 0,
    'ReorderLevel' : 0,
    'Status' : True,
    'Category' : {
        'CategoryID' : 7,
        'Step' : "Produce",
        'Description' : "Dried fruit and bean curd"
    }
}, {
    'ProductID' : 29,
    'Entity' : "Thüringer Rostbratwurst",
    'SupplierID' : 12,
    'CategoryID' : 6,
    'QuantityPerUnit' : "50 bags x 30 sausgs.",
    'Worked' : 123.7900,
    'BidDays' : 0,
    'DaysAdjust' : 0,
    'ReorderLevel' : 0,
    'Status' : True,
    'Category' : {
        'CategoryID' : 6,
        'Step' : "Meat/Poultry",
        'Description' : "Prepared meats"
    }
}, {
    'ProductID' : 30,
    'Entity' : "Nord-Ost Matjeshering",
    'SupplierID' : 13,
    'CategoryID' : 8,
    'QuantityPerUnit' : "10 - 200 g glasses",
    'Worked' : 25.8900,
    'BidDays' : 10,
    'DaysAdjust' : 0,
    'ReorderLevel' : 15,
    'Status' : False,
    'Category' : {
        'CategoryID' : 8,
        'Step' : "Seafood",
        'Description' : "Seaweed and fish"
    }
}, {
    'ProductID' : 31,
    'Entity' : "Gorgonzola Telino",
    'SupplierID' : 14,
    'CategoryID' : 4,
    'QuantityPerUnit' : "12 - 100 g pkgs",
    'Worked' : 12.5000,
    'BidDays' : 0,
    'DaysAdjust' : 70,
    'ReorderLevel' : 20,
    'Status' : False,
    'Category' : {
        'CategoryID' : 4,
        'Step' : "Dairy Products",
        'Description' : "Cheeses"
    }
}, {
    'ProductID' : 32,
    'Entity' : "Mascarpone Fabioli",
    'SupplierID' : 14,
    'CategoryID' : 4,
    'QuantityPerUnit' : "24 - 200 g pkgs.",
    'Worked' : 32.0000,
    'BidDays' : 9,
    'DaysAdjust' : 40,
    'ReorderLevel' : 25,
    'Status' : False,
    'Category' : {
        'CategoryID' : 4,
        'Step' : "Dairy Products",
        'Description' : "Cheeses"
    }
}, {
    'ProductID' : 33,
    'Entity' : "Geitost",
    'SupplierID' : 15,
    'CategoryID' : 4,
    'QuantityPerUnit' : "500 g",
    'Worked' : 2.5000,
    'BidDays' : 112,
    'DaysAdjust' : 0,
    'ReorderLevel' : 20,
    'Status' : False,
    'Category' : {
        'CategoryID' : 4,
        'Step' : "Dairy Products",
        'Description' : "Cheeses"
    }
}, {
    'ProductID' : 34,
    'Entity' : "Sasquatch Ale",
    'SupplierID' : 16,
    'CategoryID' : 1,
    'QuantityPerUnit' : "24 - 12 oz bottles",
    'Worked' : 14.0000,
    'BidDays' : 111,
    'DaysAdjust' : 0,
    'ReorderLevel' : 15,
    'Status' : False,
    'Category' : {
        'CategoryID' : 1,
        'Step' : "Beverages",
        'Description' : "Soft drinks, coffees, teas, beers, and ales"
    }
}, {
    'ProductID' : 35,
    'Entity' : "Steeleye Stout",
    'SupplierID' : 16,
    'CategoryID' : 1,
    'QuantityPerUnit' : "24 - 12 oz bottles",
    'Worked' : 18.0000,
    'BidDays' : 20,
    'DaysAdjust' : 0,
    'ReorderLevel' : 15,
    'Status' : False,
    'Category' : {
        'CategoryID' : 1,
        'Step' : "Beverages",
        'Description' : "Soft drinks, coffees, teas, beers, and ales"
    }
}, {
    'ProductID' : 36,
    'Entity' : "Inlagd Sill",
    'SupplierID' : 17,
    'CategoryID' : 8,
    'QuantityPerUnit' : "24 - 250 g  jars",
    'Worked' : 19.0000,
    'BidDays' : 112,
    'DaysAdjust' : 0,
    'ReorderLevel' : 20,
    'Status' : False,
    'Category' : {
        'CategoryID' : 8,
        'Step' : "Seafood",
        'Description' : "Seaweed and fish"
    }
}, {
    'ProductID' : 37,
    'Entity' : "Gravad lax",
    'SupplierID' : 17,
    'CategoryID' : 8,
    'QuantityPerUnit' : "12 - 500 g pkgs.",
    'Worked' : 26.0000,
    'BidDays' : 11,
    'DaysAdjust' : 50,
    'ReorderLevel' : 25,
    'Status' : False,
    'Category' : {
        'CategoryID' : 8,
        'Step' : "Seafood",
        'Description' : "Seaweed and fish"
    }
}, {
    'ProductID' : 38,
    'Entity' : "Côte de Blaye",
    'SupplierID' : 18,
    'CategoryID' : 1,
    'QuantityPerUnit' : "12 - 75 cl bottles",
    'Worked' : 263.5000,
    'BidDays' : 17,
    'DaysAdjust' : 0,
    'ReorderLevel' : 15,
    'Status' : False,
    'Category' : {
        'CategoryID' : 1,
        'Step' : "Beverages",
        'Description' : "Soft drinks, coffees, teas, beers, and ales"
    }
}, {
    'ProductID' : 39,
    'Entity' : "Chartreuse verte",
    'SupplierID' : 18,
    'CategoryID' : 1,
    'QuantityPerUnit' : "750 cc per bottle",
    'Worked' : 18.0000,
    'BidDays' : 69,
    'DaysAdjust' : 0,
    'ReorderLevel' : 5,
    'Status' : False,
    'Category' : {
        'CategoryID' : 1,
        'Step' : "Beverages",
        'Description' : "Soft drinks, coffees, teas, beers, and ales"
    }
}, {
    'ProductID' : 40,
    'Entity' : "Boston Crab Meat",
    'SupplierID' : 19,
    'CategoryID' : 8,
    'QuantityPerUnit' : "24 - 4 oz tins",
    'Worked' : 18.4000,
    'BidDays' : 123,
    'DaysAdjust' : 0,
    'ReorderLevel' : 30,
    'Status' : False,
    'Category' : {
        'CategoryID' : 8,
        'Step' : "Seafood",
        'Description' : "Seaweed and fish"
    }
}, {
    'ProductID' : 41,
    'Entity' : "Jack's New England Clam Chowder",
    'SupplierID' : 19,
    'CategoryID' : 8,
    'QuantityPerUnit' : "12 - 12 oz cans",
    'Worked' : 9.6500,
    'BidDays' : 85,
    'DaysAdjust' : 0,
    'ReorderLevel' : 10,
    'Status' : False,
    'Category' : {
        'CategoryID' : 8,
        'Step' : "Seafood",
        'Description' : "Seaweed and fish"
    }
}, {
    'ProductID' : 42,
    'Entity' : "Singaporean Hokkien Fried Mee",
    'SupplierID' : 20,
    'CategoryID' : 5,
    'QuantityPerUnit' : "32 - 1 kg pkgs.",
    'Worked' : 14.0000,
    'BidDays' : 26,
    'DaysAdjust' : 0,
    'ReorderLevel' : 0,
    'Status' : True,
    'Category' : {
        'CategoryID' : 5,
        'Step' : "Grains/Cereals",
        'Description' : "Breads, crackers, pasta, and cereal"
    }
}, {
    'ProductID' : 43,
    'Entity' : "Ipoh Coffee",
    'SupplierID' : 20,
    'CategoryID' : 1,
    'QuantityPerUnit' : "16 - 500 g tins",
    'Worked' : 46.0000,
    'BidDays' : 17,
    'DaysAdjust' : 10,
    'ReorderLevel' : 25,
    'Status' : False,
    'Category' : {
        'CategoryID' : 1,
        'Step' : "Beverages",
        'Description' : "Soft drinks, coffees, teas, beers, and ales"
    }
}, {
    'ProductID' : 44,
    'Entity' : "Gula Malacca",
    'SupplierID' : 20,
    'CategoryID' : 2,
    'QuantityPerUnit' : "20 - 2 kg bags",
    'Worked' : 19.4500,
    'BidDays' : 27,
    'DaysAdjust' : 0,
    'ReorderLevel' : 15,
    'Status' : False,
    'Category' : {
        'CategoryID' : 2,
        'Step' : "Condiments",
        'Description' : "Sweet and savory sauces, relishes, spreads, and seasonings"
    }
}, {
    'ProductID' : 45,
    'Entity' : "Rogede sild",
    'SupplierID' : 21,
    'CategoryID' : 8,
    'QuantityPerUnit' : "1k pkg.",
    'Worked' : 9.5000,
    'BidDays' : 5,
    'DaysAdjust' : 70,
    'ReorderLevel' : 15,
    'Status' : False,
    'Category' : {
        'CategoryID' : 8,
        'Step' : "Seafood",
        'Description' : "Seaweed and fish"
    }
}, {
    'ProductID' : 46,
    'Entity' : "Spegesild",
    'SupplierID' : 21,
    'CategoryID' : 8,
    'QuantityPerUnit' : "4 - 450 g glasses",
    'Worked' : 12.0000,
    'BidDays' : 95,
    'DaysAdjust' : 0,
    'ReorderLevel' : 0,
    'Status' : False,
    'Category' : {
        'CategoryID' : 8,
        'Step' : "Seafood",
        'Description' : "Seaweed and fish"
    }
}, {
    'ProductID' : 47,
    'Entity' : "Zaanse koeken",
    'SupplierID' : 22,
    'CategoryID' : 3,
    'QuantityPerUnit' : "10 - 4 oz boxes",
    'Worked' : 9.5000,
    'BidDays' : 36,
    'DaysAdjust' : 0,
    'ReorderLevel' : 0,
    'Status' : False,
    'Category' : {
        'CategoryID' : 3,
        'Step' : "Confections",
        'Description' : "Desserts, candies, and sweet breads"
    }
}, {
    'ProductID' : 48,
    'Entity' : "Chocolade",
    'SupplierID' : 22,
    'CategoryID' : 3,
    'QuantityPerUnit' : "10 pkgs.",
    'Worked' : 12.7500,
    'BidDays' : 15,
    'DaysAdjust' : 70,
    'ReorderLevel' : 25,
    'Status' : False,
    'Category' : {
        'CategoryID' : 3,
        'Step' : "Confections",
        'Description' : "Desserts, candies, and sweet breads"
    }
}, {
    'ProductID' : 49,
    'Entity' : "Maxilaku",
    'SupplierID' : 23,
    'CategoryID' : 3,
    'QuantityPerUnit' : "24 - 50 g pkgs.",
    'Worked' : 20.0000,
    'BidDays' : 10,
    'DaysAdjust' : 60,
    'ReorderLevel' : 15,
    'Status' : False,
    'Category' : {
        'CategoryID' : 3,
        'Step' : "Confections",
        'Description' : "Desserts, candies, and sweet breads"
    }
}, {
    'ProductID' : 50,
    'Entity' : "Valkoinen suklaa",
    'SupplierID' : 23,
    'CategoryID' : 3,
    'QuantityPerUnit' : "12 - 100 g bars",
    'Worked' : 16.2500,
    'BidDays' : 65,
    'DaysAdjust' : 0,
    'ReorderLevel' : 30,
    'Status' : False,
    'Category' : {
        'CategoryID' : 3,
        'Step' : "Confections",
        'Description' : "Desserts, candies, and sweet breads"
    }
}, {
    'ProductID' : 51,
    'Entity' : "Manjimup Dried Apples",
    'SupplierID' : 24,
    'CategoryID' : 7,
    'QuantityPerUnit' : "50 - 300 g pkgs.",
    'Worked' : 53.0000,
    'BidDays' : 20,
    'DaysAdjust' : 0,
    'ReorderLevel' : 10,
    'Status' : False,
    'Category' : {
        'CategoryID' : 7,
        'Step' : "Produce",
        'Description' : "Dried fruit and bean curd"
    }
}, {
    'ProductID' : 52,
    'Entity' : "Filo Mix",
    'SupplierID' : 24,
    'CategoryID' : 5,
    'QuantityPerUnit' : "16 - 2 kg boxes",
    'Worked' : 7.0000,
    'BidDays' : 38,
    'DaysAdjust' : 0,
    'ReorderLevel' : 25,
    'Status' : False,
    'Category' : {
        'CategoryID' : 5,
        'Step' : "Grains/Cereals",
        'Description' : "Breads, crackers, pasta, and cereal"
    }
}, {
    'ProductID' : 53,
    'Entity' : "Perth Pasties",
    'SupplierID' : 24,
    'CategoryID' : 6,
    'QuantityPerUnit' : "48 pieces",
    'Worked' : 32.8000,
    'BidDays' : 0,
    'DaysAdjust' : 0,
    'ReorderLevel' : 0,
    'Status' : True,
    'Category' : {
        'CategoryID' : 6,
        'Step' : "Meat/Poultry",
        'Description' : "Prepared meats"
    }
}, {
    'ProductID' : 54,
    'Entity' : "Tourtière",
    'SupplierID' : 25,
    'CategoryID' : 6,
    'QuantityPerUnit' : "16 pies",
    'Worked' : 7.4500,
    'BidDays' : 21,
    'DaysAdjust' : 0,
    'ReorderLevel' : 10,
    'Status' : False,
    'Category' : {
        'CategoryID' : 6,
        'Step' : "Meat/Poultry",
        'Description' : "Prepared meats"
    }
}, {
    'ProductID' : 55,
    'Entity' : "Pâté chinois",
    'SupplierID' : 25,
    'CategoryID' : 6,
    'QuantityPerUnit' : "24 boxes x 2 pies",
    'Worked' : 24.0000,
    'BidDays' : 115,
    'DaysAdjust' : 0,
    'ReorderLevel' : 20,
    'Status' : False,
    'Category' : {
        'CategoryID' : 6,
        'Step' : "Meat/Poultry",
        'Description' : "Prepared meats"
    }
}, {
    'ProductID' : 56,
    'Entity' : "Gnocchi di nonna Alice",
    'SupplierID' : 26,
    'CategoryID' : 5,
    'QuantityPerUnit' : "24 - 250 g pkgs.",
    'Worked' : 38.0000,
    'BidDays' : 21,
    'DaysAdjust' : 10,
    'ReorderLevel' : 30,
    'Status' : False,
    'Category' : {
        'CategoryID' : 5,
        'Step' : "Grains/Cereals",
        'Description' : "Breads, crackers, pasta, and cereal"
    }
}, {
    'ProductID' : 57,
    'Entity' : "Ravioli Angelo",
    'SupplierID' : 26,
    'CategoryID' : 5,
    'QuantityPerUnit' : "24 - 250 g pkgs.",
    'Worked' : 19.5000,
    'BidDays' : 36,
    'DaysAdjust' : 0,
    'ReorderLevel' : 20,
    'Status' : False,
    'Category' : {
        'CategoryID' : 5,
        'Step' : "Grains/Cereals",
        'Description' : "Breads, crackers, pasta, and cereal"
    }
}, {
    'ProductID' : 58,
    'Entity' : "Escargots de Bourgogne",
    'SupplierID' : 27,
    'CategoryID' : 8,
    'QuantityPerUnit' : "24 pieces",
    'Worked' : 13.2500,
    'BidDays' : 62,
    'DaysAdjust' : 0,
    'ReorderLevel' : 20,
    'Status' : False,
    'Category' : {
        'CategoryID' : 8,
        'Step' : "Seafood",
        'Description' : "Seaweed and fish"
    }
}, {
    'ProductID' : 59,
    'Entity' : "Raclette Courdavault",
    'SupplierID' : 28,
    'CategoryID' : 4,
    'QuantityPerUnit' : "5 kg pkg.",
    'Worked' : 55.0000,
    'BidDays' : 79,
    'DaysAdjust' : 0,
    'ReorderLevel' : 0,
    'Status' : False,
    'Category' : {
        'CategoryID' : 4,
        'Step' : "Dairy Products",
        'Description' : "Cheeses"
    }
}, {
    'ProductID' : 60,
    'Entity' : "Camembert Pierrot",
    'SupplierID' : 28,
    'CategoryID' : 4,
    'QuantityPerUnit' : "15 - 300 g rounds",
    'Worked' : 34.0000,
    'BidDays' : 19,
    'DaysAdjust' : 0,
    'ReorderLevel' : 0,
    'Status' : False,
    'Category' : {
        'CategoryID' : 4,
        'Step' : "Dairy Products",
        'Description' : "Cheeses"
    }
}, {
    'ProductID' : 61,
    'Entity' : "Sirop d'érable",
    'SupplierID' : 29,
    'CategoryID' : 2,
    'QuantityPerUnit' : "24 - 500 ml bottles",
    'Worked' : 28.5000,
    'BidDays' : 113,
    'DaysAdjust' : 0,
    'ReorderLevel' : 25,
    'Status' : False,
    'Category' : {
        'CategoryID' : 2,
        'Step' : "Condiments",
        'Description' : "Sweet and savory sauces, relishes, spreads, and seasonings"
    }
}, {
    'ProductID' : 62,
    'Entity' : "Tarte au sucre",
    'SupplierID' : 29,
    'CategoryID' : 3,
    'QuantityPerUnit' : "48 pies",
    'Worked' : 49.3000,
    'BidDays' : 17,
    'DaysAdjust' : 0,
    'ReorderLevel' : 0,
    'Status' : False,
    'Category' : {
        'CategoryID' : 3,
        'Step' : "Confections",
        'Description' : "Desserts, candies, and sweet breads"
    }
}, {
    'ProductID' : 63,
    'Entity' : "Vegie-spread",
    'SupplierID' : 7,
    'CategoryID' : 2,
    'QuantityPerUnit' : "15 - 625 g jars",
    'Worked' : 43.9000,
    'BidDays' : 24,
    'DaysAdjust' : 0,
    'ReorderLevel' : 5,
    'Status' : False,
    'Category' : {
        'CategoryID' : 2,
        'Step' : "Condiments",
        'Description' : "Sweet and savory sauces, relishes, spreads, and seasonings"
    }
}, {
    'ProductID' : 64,
    'Entity' : "Wimmers gute Semmelknödel",
    'SupplierID' : 12,
    'CategoryID' : 5,
    'QuantityPerUnit' : "20 bags x 4 pieces",
    'Worked' : 33.2500,
    'BidDays' : 22,
    'DaysAdjust' : 80,
    'ReorderLevel' : 30,
    'Status' : False,
    'Category' : {
        'CategoryID' : 5,
        'Step' : "Grains/Cereals",
        'Description' : "Breads, crackers, pasta, and cereal"
    }
}, {
    'ProductID' : 65,
    'Entity' : "Louisiana Fiery Hot Pepper Sauce",
    'SupplierID' : 2,
    'CategoryID' : 2,
    'QuantityPerUnit' : "32 - 8 oz bottles",
    'Worked' : 21.0500,
    'BidDays' : 76,
    'DaysAdjust' : 0,
    'ReorderLevel' : 0,
    'Status' : False,
    'Category' : {
        'CategoryID' : 2,
        'Step' : "Condiments",
        'Description' : "Sweet and savory sauces, relishes, spreads, and seasonings"
    }
}, {
    'ProductID' : 66,
    'Entity' : "Louisiana Hot Spiced Okra",
    'SupplierID' : 2,
    'CategoryID' : 2,
    'QuantityPerUnit' : "24 - 8 oz jars",
    'Worked' : 17.0000,
    'BidDays' : 4,
    'DaysAdjust' : 100,
    'ReorderLevel' : 20,
    'Status' : False,
    'Category' : {
        'CategoryID' : 2,
        'Step' : "Condiments",
        'Description' : "Sweet and savory sauces, relishes, spreads, and seasonings"
    }
}, {
    'ProductID' : 67,
    'Entity' : "Laughing Lumberjack Lager",
    'SupplierID' : 16,
    'CategoryID' : 1,
    'QuantityPerUnit' : "24 - 12 oz bottles",
    'Worked' : 14.0000,
    'BidDays' : 52,
    'DaysAdjust' : 0,
    'ReorderLevel' : 10,
    'Status' : False,
    'Category' : {
        'CategoryID' : 1,
        'Step' : "Beverages",
        'Description' : "Soft drinks, coffees, teas, beers, and ales"
    }
}, {
    'ProductID' : 68,
    'Entity' : "Scottish Longbreads",
    'SupplierID' : 8,
    'CategoryID' : 3,
    'QuantityPerUnit' : "10 boxes x 8 pieces",
    'Worked' : 12.5000,
    'BidDays' : 6,
    'DaysAdjust' : 10,
    'ReorderLevel' : 15,
    'Status' : False,
    'Category' : {
        'CategoryID' : 3,
        'Step' : "Confections",
        'Description' : "Desserts, candies, and sweet breads"
    }
}, {
    'ProductID' : 69,
    'Entity' : "Gudbrandsdalsost",
    'SupplierID' : 15,
    'CategoryID' : 4,
    'QuantityPerUnit' : "10 kg pkg.",
    'Worked' : 36.0000,
    'BidDays' : 26,
    'DaysAdjust' : 0,
    'ReorderLevel' : 15,
    'Status' : False,
    'Category' : {
        'CategoryID' : 4,
        'Step' : "Dairy Products",
        'Description' : "Cheeses"
    }
}, {
    'ProductID' : 70,
    'Entity' : "Outback Lager",
    'SupplierID' : 7,
    'CategoryID' : 1,
    'QuantityPerUnit' : "24 - 355 ml bottles",
    'Worked' : 15.0000,
    'BidDays' : 15,
    'DaysAdjust' : 10,
    'ReorderLevel' : 30,
    'Status' : False,
    'Category' : {
        'CategoryID' : 1,
        'Step' : "Beverages",
        'Description' : "Soft drinks, coffees, teas, beers, and ales"
    }
}, {
    'ProductID' : 71,
    'Entity' : "Flotemysost",
    'SupplierID' : 15,
    'CategoryID' : 4,
    'QuantityPerUnit' : "10 - 500 g pkgs.",
    'Worked' : 21.5000,
    'BidDays' : 26,
    'DaysAdjust' : 0,
    'ReorderLevel' : 0,
    'Status' : False,
    'Category' : {
        'CategoryID' : 4,
        'Step' : "Dairy Products",
        'Description' : "Cheeses"
    }
}, {
    'ProductID' : 72,
    'Entity' : "Mozzarella di Giovanni",
    'SupplierID' : 14,
    'CategoryID' : 4,
    'QuantityPerUnit' : "24 - 200 g pkgs.",
    'Worked' : 34.8000,
    'BidDays' : 14,
    'DaysAdjust' : 0,
    'ReorderLevel' : 0,
    'Status' : False,
    'Category' : {
        'CategoryID' : 4,
        'Step' : "Dairy Products",
        'Description' : "Cheeses"
    }
}, {
    'ProductID' : 73,
    'Entity' : "Röd Kaviar",
    'SupplierID' : 17,
    'CategoryID' : 8,
    'QuantityPerUnit' : "24 - 150 g jars",
    'Worked' : 15.0000,
    'BidDays' : 101,
    'DaysAdjust' : 0,
    'ReorderLevel' : 5,
    'Status' : False,
    'Category' : {
        'CategoryID' : 8,
        'Step' : "Seafood",
        'Description' : "Seaweed and fish"
    }
}, {
    'ProductID' : 74,
    'Entity' : "Longlife Tofu",
    'SupplierID' : 4,
    'CategoryID' : 7,
    'QuantityPerUnit' : "5 kg pkg.",
    'Worked' : 10.0000,
    'BidDays' : 4,
    'DaysAdjust' : 20,
    'ReorderLevel' : 5,
    'Status' : False,
    'Category' : {
        'CategoryID' : 7,
        'Step' : "Produce",
        'Description' : "Dried fruit and bean curd"
    }
}, {
    'ProductID' : 75,
    'Entity' : "Rhönbräu Klosterbier",
    'SupplierID' : 12,
    'CategoryID' : 1,
    'QuantityPerUnit' : "24 - 0.5 l bottles",
    'Worked' : 7.7500,
    'BidDays' : 125,
    'DaysAdjust' : 0,
    'ReorderLevel' : 25,
    'Status' : False,
    'Category' : {
        'CategoryID' : 1,
        'Step' : "Beverages",
        'Description' : "Soft drinks, coffees, teas, beers, and ales"
    }
}, {
    'ProductID' : 76,
    'Entity' : "Lakkalikööri",
    'SupplierID' : 23,
    'CategoryID' : 1,
    'QuantityPerUnit' : "500 ml",
    'Worked' : 18.0000,
    'BidDays' : 57,
    'DaysAdjust' : 0,
    'ReorderLevel' : 20,
    'Status' : False,
    'Category' : {
        'CategoryID' : 1,
        'Step' : "Beverages",
        'Description' : "Soft drinks, coffees, teas, beers, and ales"
    }
}, {
    'ProductID' : 77,
    'Entity' : "Original Frankfurter grüne Soße",
    'SupplierID' : 12,
    'CategoryID' : 2,
    'QuantityPerUnit' : "12 boxes",
    'Worked' : 13.0000,
    'BidDays' : 32,
    'DaysAdjust' : 0,
    'ReorderLevel' : 15,
    'Status' : False,
    'Category' : {
        'CategoryID' : 2,
        'Step' : "Condiments",
        'Description' : "Sweet and savory sauces, relishes, spreads, and seasonings"
    }
}]

from qshot.api import find
tasks = find('Task', projectname='elias', link_type='Sequence')

TASKS = []
for i, t in enumerate(tasks):
	if 'animatic' in t.code.lower():
		continue
	TASKS.append({
	    'ProductID' : i,
	    'Entity' :     t.code.split('_'),
	    #'SupplierID' : i,
	    #'CategoryID' : i,
	    'QuantityPerUnit' : "12 boxes",
	    'Worked' :     t.worked or 0,
	    'BidDays' :    t.bid_days,
	    'DaysAdjust' : t.days_adjust,
	    'ReorderLevel' : 15,
	    'Status' : t.status,
	    'Artist' : t.usernames,
	    'Category' : {
	        'CategoryID' : i,
	        'Step' : t.step.capitalize(),
	        'Description' : t.code
	    }
	})