from flask import Flask, render_template, redirect, url_for, request
from pprint import pp
import finance.util as util

app = Flask(__name__)

@app.template_filter('remove_0_from_date')
def remove_0_from_date(date):
    if isinstance(date, list):
        fixed_date = []
        for date_part in date:
            if date_part.startswith('0'):
                date_part = date_part[1:]
            fixed_date.append(date_part)
        return fixed_date

    if date.startswith('0'):
        return date[1:]
    return date

@app.route('/')
def transactions():
    date = request.args.getlist("date")
    if not date:
        date = util.get_todays_date(size=2)
    if len(date) == 3:
        date = date[:-1]
    date = util.add_0_to_date(date)
    d = util.go_to_layer(date)

    return render_template("transactions.html", date=date, days=d, calc_total=util.calc_total)
 
@app.route('/change_month/', methods=["POST"])
def change_month():
    change = request.args.get("change")
    date = request.args.getlist("date")

    date = util.change_date(date, change)

    return redirect(url_for('transactions', date=date))

@app.route('/change_date', methods=['POST'])
def change_date():
    change = int(request.args.get("change"))
    date = request.args.getlist("date")

    date = util.change_date(date, change)

    if len(date) == 1:
        view = 'yearly'
    else:
        view = 'monthly'
    
    return redirect(url_for('stats', view=view, date=date))

@app.route('/stats/<view>')
def stats(view):
    date = request.args.getlist("date")
    if not date:
        if view == "yearly":
            date = util.get_todays_date(size=1)
        elif view == "monthly":
            date = util.get_todays_date(size=2)

    return render_template("stats.html", date=date, view=view, calc_total=util.calc_total)

@app.route('/stats/change_view', methods=['POST'])
def change_view():
    view = request.form.get("view")

    return redirect(url_for("stats", view=view))

@app.route('/new_transaction')
def new_transaction():
    date = util.get_todays_date(size=3)
    date = util.add_0_to_date(date)
    return render_template('new_transaction.html', date=date)

@app.route('/new_transaction', methods=['POST'])
def submitted_transaction():
    date, item = util.get_values_from_form(request.form)
    util.add_item(date, item)

    return redirect(url_for('transactions', date=date))

@app.route('/edit_item/<item_id>')
def edit_item(item_id):
    date = util.find_date(item_id)
    transaction = util.go_to_layer([*date, item_id])

    return render_template('edit_item.html', date=date, item_id=item_id, transaction=transaction)

@app.route('/update_item/<item_id>', methods=['POST'])
def update_item(item_id):
    date, item = util.get_values_from_form(request.form)
    util.add_item(date, item)
    
    old_date = util.find_date(item_id)

    util.remove_item(old_date, item_id)
    util.remove_empty_layers(old_date)

    return redirect(url_for('transactions', date=date))

@app.route('/delete_item/<item_id>', methods=['POST'])
def delete_item(item_id):
    date = util.find_date(item_id)
    util.remove_item(date, item_id)
    util.remove_empty_layers(date)

    return redirect(url_for('transactions', date=date))

if __name__ == '__main__':
    app.run(debug=True, port=5003) 