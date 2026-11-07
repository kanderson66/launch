from pprint import pp
import json
from uuid import uuid4
import datetime as dt
 
# Year, month, day, ID: [type, amount, category, account, desc]
# data = {}
def load_data():
    with open('finance/data/entries.json', 'r') as file:
        data = json.load(file)
    data = sort_data(data)
    
    return data

def write_data(data):
    with open('finance/data/entries.json', 'w') as file:
        json.dump(data, file, indent=4)

def sort_data(data):
    if not data:
        return

    for year in data:
        for month in data[year]:
            data[year][month] = dict(sorted(data[year][month].items()))
        data[year] = dict(sorted(data[year].items()))
    data = dict(sorted(data.items()))
    
    return data

def add_item(date, item):
    data = load_data()
    day = go_to_layer(date, d=data)
    id = str(uuid4())
    fields = ["type", "account", "category", "amount", "desc"]

    day[id] = {field: item[idx] for idx, field in enumerate(fields)}

    write_data(data)

def move_item(item_id, new_date):
    old_date = find_date(item_id)
    transaction = go_to_layer([*old_date, item_id])
    
    add_item(new_date, list(transaction.values()))
    remove_item(old_date, item_id)
    
    remove_empty_layers(old_date)

def remove_item(date, item_id):
    data = load_data()

    d = go_to_layer(date, d=data)
    d.pop(item_id)

    write_data(data)

def remove_empty_layers(date):
    data = load_data()

    d = go_to_layer(date, d=data)
    loop_count = -1
    
    while not d:
        d = go_to_layer(date[:loop_count], d=data)
        d.pop(date[loop_count])
        loop_count -= 1

    write_data(data)

def find_date(item_id):
    data = load_data()
    for year, months in data.items():
        for month, days in months.items():
            for day, transactions in days.items():
                if item_id in transactions:
                    return [year, month, day]
    return None  # ID not found

def go_to_layer(date, d=None):
    if d == None:
        d = load_data()
    for date_part in date:
        d = d.setdefault(date_part, {})
    return d

def calc_total(date, filters=[]):
    total = 0
    layer = go_to_layer(date)

    for key in layer:
        # date has year, month, and day.    Key is id
        if complete_date(date):
            transaction = list(layer[key].values())

            if matches_filters(transaction, filters):
                total += int(layer[key]["amount"])
        else:
            # date missing month and/or day.    Key is month or day- add onto current date and redo
            total += calc_total([*date, key], filters)
    return total

def complete_date(date):
    return len(date) == 3

def matches_filters(transaction, filters):
    for filter in filters:
        if filter not in transaction:
            return False
    return True

def add_0_to_date(date):
    fixed_date = []
    for item in date:
        if len(item) == 1:
            item = '0' + item
        fixed_date.append(item)
    return fixed_date

def get_todays_date(size=3):
    date = dt.datetime.now()
    date = [str(date.year), str(date.month), str(date.day)]
    return date[:size]

def get_values_from_form(form):
    item = []
    for value in form.values():
        item.append(value)
    date = item.pop(0)
    date = date.split(', ')
    date = add_0_to_date(date)
    
    return date, item

def change_date(date, change):
    change = int(change)
    
    if len(date) == 1:
        date = int(date[0]) + change
        return [str(date)]

    year = int(date[0])
    month = int(date[1])
    
    month += change
    if month == 13:
        year += 1
        month = "01"
    elif month == 0:
        year -= 1
        month = "12"
        
    return [str(year), str(month)]
        