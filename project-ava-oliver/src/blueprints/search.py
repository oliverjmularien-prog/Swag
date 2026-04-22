
from flask import Blueprint, render_template, request, redirect, url_for, session, jsonify
from main import parse_state_input
from blueprints.extensions import trends, get_db_path
import sqlite3
import os








search_bp = Blueprint('search', __name__)


@search_bp.route("/search", methods=["GET"])
def search():
    return render_template("search.html")


@search_bp.route("/api/search", methods=["POST"])
def api_search():
    # Force JSON parsing and fallback to an empty dict if it fails
    data = request.get_json(silent=True) or {}
    
    # Grab the choice
    user_choice = str(data.get("menu_choice", "")) 
    action = data.get("action")
    
    analysis_output = "No data."
    if action == "show_commodities":
        return jsonify({"result": trends.list_commodities()})

    if user_choice == "1":
        analysis_output = trends.display_results()
    elif user_choice == "2":
        analysis_output = trends.get_top_growing()
    elif user_choice == "3":   
        analysis_output = trends.get_declining()
    elif user_choice == "4":
        analysis_output = trends.show_trend(data.get("commodity_name"))
    elif user_choice == "5":
        commodities_str = data.get("compare_commodities", "").strip()
        commodities = [c.strip() for c in commodities_str.split(",") if c.strip()]
        analysis_output = trends.compare_commodities(commodities)
    elif user_choice == "6":
        try:
            start = int(data.get("start_year") or 2018)
            end = int(data.get("end_year") or 2025)
            trends.set_year_range(start, end)
            analysis_output = trends.analyze_data()
        except ValueError:
            analysis_output = "Error: Please enter valid numbers for years."
    elif user_choice == "7":
        state_input = data.get("state_input", "")
        trends.set_state_filter(parse_state_input(state_input))
        analysis_output = trends.analyze_data()

    return jsonify({"result": analysis_output})

#------------testing apis---------------#
@search_bp.route("/api/trends")
def api_trends():
    """
    Use this to test the api end point of trends
    RETURN :: json with trend data
    takes out all of the "dead data"
    """
    return jsonify(trends.get_trends_data())

@search_bp.route("/api/trends/top")
def api_top():
    """
    Use this to test api endpoint of the top trends
    """
    return jsonify(trends.get_top_growing_data(5))

@search_bp.route("/api/trends/declining")
def api_declining():
    return jsonify(trends.get_declining_data(5))

@search_bp.route("/api/trends/<commodity>")
def api_commodity(commodity):
    data = trends.get_commodity_data(commodity)
    if not data:
        return jsonify({"error": f"'{commodity}' not found"}), 404
    return jsonify(data)

@search_bp.route("/api/commodities")
def api_commodities():
    return jsonify(trends.get_unique_commodities())




# ------------ search -------------- #
# @app.route("/search", methods=["GET", "POST"])
# def search():
#     commodities = trends.get_unique_commodities()
#     chart_data = None
#     chart_type = "line"
#     title = ""

#     if request.method == "POST":
#         choice = request.form.get("menu_choice")
#         chart_type = request.form.get("chart_type", "line")

#         if choice == "2":
#             chart_data = trends.get_top_growing_data(10)
#             title = "Top Growing Commodities"
#             chart_type = "bar"

#         elif choice == "3":
#             chart_data = trends.get_declining_data(10)
#             title = "Top Declining Commodities"
#             chart_type = "bar"

#         elif choice == "4":
#             commodity = request.form.get("commodity_name", "").upper()
#             chart_data = trends.get_commodity_data(commodity)
#             title = commodity

#         elif choice == "5":
#             c1 = request.form.get("commodity1", "").upper()
#             c2 = request.form.get("commodity2", "").upper()
#             chart_data = trends.get_compare_data([c1, c2])
#             title = f"{c1} vs {c2}"

#     return render_template("test_search.html",
#         commodities=commodities,
#         chart_data=chart_data,
#         chart_type=chart_type,
#         title=title
#     )


# testing each chart type 
@search_bp.route("/test-chart/", defaults={"search_item": None})
@search_bp.route("/test-chart/<search_item>")
def test_chart(search_item):
    """
    This can be used for testing + learning the charts.js 
    (DO NOT KEEP IN FINAL PRODUCTION!)
    """
    if not search_item:
        search_item = request.args.get('search_item', 'HEMP')
    search_item = search_item.upper()
    start_year = request.args.get('start', type=int)
    end_year = request.args.get('end', type=int)
    chart_type = request.args.get('chart_type', 'line')
    data = trends.get_commodity_data(search_item, start_year, end_year)
    commodities = trends.get_unique_commodities()
    return render_template("test_chart.html", data=data, start_year=start_year, end_year=end_year, chart_type=chart_type, commodities=commodities)

@search_bp.route("/test-chart/top/<direction>")
def test_chart_top(direction):
    """
    This can be used for testing + learning the charts.js 
    (DO NOT KEEP IN FINAL PRODUCTION!)
    """
    if direction == 'growing':
        data = trends.get_top_growing_data(10)
        title = "Top Growing Commodities"
    else:
        data = trends.get_declining_data(10)
        title = "Top Declining Commodities"
    chart_type = request.args.get('chart_type', 'bar')
    commodities = trends.get_unique_commodities()
    return render_template("test_chart_top.html", data=data, title=title, chart_type=chart_type, commodities=commodities)

@search_bp.route("/test-chart/compare")
def test_chart_compare():
    """
    This can be used for testing + learning the charts.js 
    (DO NOT KEEP IN FINAL PRODUCTION!)
    """
    commodity1 = request.args.get('commodity1', '').upper()
    commodity2 = request.args.get('commodity2', '').upper()
    
    commodities_input = [c for c in [commodity1, commodity2] if c]
    chart_type = request.args.get('chart_type', 'line')
    data = trends.get_compare_data(commodities_input) if commodities_input else []
    commodities = trends.get_unique_commodities()
    
    return render_template("test_chart_compare.html", 
        data=data, 
        chart_type=chart_type, 
        commodities=commodities,
        commodity1=commodity1,
        commodity2=commodity2
    )

@search_bp.route("/api/save_commodity_form", methods=["POST"])
def save_commodity_form():
    
    if 'username' not in session:
        return redirect(url_for('auth.login'))
    commodity = request.form.get("commodity")
    conn = sqlite3.connect(get_db_path())
    try:
        count = conn.execute(
            "SELECT COUNT(*) FROM saved_commodities WHERE username = ?",
            (session['username'],)
        ).fetchone()[0]
        if count < 5:
            conn.execute(
                "INSERT OR IGNORE INTO saved_commodities (username, commodity) VALUES (?, ?)",
                (session['username'], commodity)
            )
            conn.commit()
    finally:
        conn.close()
    return redirect(url_for('search.search'))
