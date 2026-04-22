# Overall Description
Agritrend is a web-based agriculture analysis platform designed to serve 
farmers in the agriculture sector of Maine, Vermont, and New Hampshire. Users are able to create acounts and then create personalized dashboards to track commodities they are interested in. Charts will be displayed in multiple ways through Highcharts. The web platform will also include a search and filtering tool which closely aligns with the original intent of the product. Registered users will be able to sign up to recieve a weekly email summary of their tracked commodities via smtplib. The goal is to turn raw USDA agricultural data into clear, actionable insight for anyone making planting or investment decisions within the Northeast region.  

## Program seeks to answer the question
  - How has general (or more specific) agriculture trends changed throughout previous years in Maine, Vermont, and New Hampshire and what does this entail for the users decisions going forward?

## Use Cases
  - Reviewing data to decide what to plant / invest money into
  - Reviewing data to gain insight into the growth of overall agriculture in
  Maine, Vermont, and New Hampshire
  - Allows users to create personalized dashboards to view specified data sets with access to the optional weekly email update on their movement.
  - Farmers and investors reviewing multi-year commodity trends to inform planting 
    or investment decisions in the ME/VT/NH region.

  - User X wants to see the declining commodity trends for ME/VT/NH. They log onto their existing account on Agritrend and filter their search to the top 5 declining commodities. They pin this data to their dashboard so that when they log in next, it will show up without them having to search for it. On their dashboard they have existing trends and filters that they have previously pinned to view specified data sets 

  - User Y is trying to determine what to invest in for crops this season. They want to understand the trends of crops and what has done well versus what has not over the past 5 years. They register a new account on Agritrend and filter a search for the past five years. They then sign up for email updates on the current trends to stay in the loop with what to buy this season. This allows them to review multi-year commodity trends to inform planting or investment decisions in the region.


---

# Data Set
The platform uses two data sources. The first is the original 
Maine/Vermont/New Hampshire Crops and Livestock CSV (2018-2025), aggregated from 
farmers.gov and containing roughly 2,657 records across fields including year, 
state, commodity, data item, value, and unit. The second is agritrend.db, a SQLite 
database created by a one-time migration script that converts the CSV into a 
permanent relational store. This database contains four tables: records (one row 
per CSV entry), users (id, username, hashed password, email), and dashboard_items 
(linking a user to a tracked commodity and state). Once the migration is run, the 
CSV and the original DataLoader class are no longer needed — Flask queries the 
database directly. All data is public domain and may be used freely. Throughout
our iterations to this project, we will create a backend program which automatically
converts the raw CSV dataset into easily manageable SQL database.

## Conceptual Entities

The following conceptual entities are derived from the dataset and the application
domain:

**Record:** A single row of agriculture data from the farmers.gov CSV. Each record
represents one measurement of a commodity in a given state and year. For example,
a record might capture that Maine produced 12,500 acres of corn in 2020. In the
database this maps directly to the `records` table.

**Commodity:** A type of agricultural product tracked across the dataset, such as
CORN, MILK, MAPLE SYRUP, or CATTLE. Commodities are the primary unit of analysis —
users track, search, and compare by commodity.

**Trend:** A derived entity computed by the DataAnalyzer from a series of records
for a given commodity over time. A trend captures whether a commodity is growing,
declining, or stable across the ME/VT/NH region, expressed as an overall percent
change or a year-over-year average.

**Metric:** A specific measurement type within a trend, such as acres harvested or
total production. A single commodity trend may contain multiple metrics, each with
its own time series of data points.

**User:** A registered account on the Agritrend platform. Users have a username,
email, and hashed password stored in the `users` table. Each user owns a set of
dashboard items representing the commodities they have chosen to track.

**Dashboard Item:** A link between a user and a commodity they are tracking,
stored in the `dashboard_items` table. Each dashboard item records the user ID,
commodity name, and optionally the state filter applied.

---

# Functional Requirements

The following is a high-level list of the functionality the Agritrend web application
will provide:

- **User Authentication:** Users can register, log in, log out, and maintain sessions.
  Passwords are stored as hashed values using Werkzeug. Admin credentials are stored
  separately in a .env file.

- **Personalized Dashboard:** Authenticated users can build a personal dashboard by
  adding and removing commodities they wish to track. Each tracked commodity is
  displayed as an interactive Highcharts line graph showing values from 2018-2025.
  The dashboard also surfaces a summary of the user's top growing and declining
  tracked commodities.

- **Search and Filter Tool:** Any authenticated user can search the full dataset by
  commodity name, state (Maine, Vermont, New Hampshire), and year range. Results are
  rendered as Highcharts line charts alongside a data table showing year-by-year
  values, overall percent change, and year-over-year percent change — mirroring the
  behavior of the original CLI tool.

- **Weekly Email Summaries:** Registered users can opt in to receive a weekly email
  digest via smtplib summarizing movement in their tracked commodities, highlighting
  the top growing and declining items from their dashboard.

- **Admin Panel:** An admin user (credentials stored in .env) can log into a
  protected admin panel to view all registered accounts, including usernames and
  emails, and remove users if needed.

- **Data Persistence:** All agriculture records, user accounts, and dashboard
  configurations are stored persistently in agritrend.db, a SQLite database
  generated from the source CSV via a one-time migration script.

---

# Development Environment Overview

**GitHub Remote Repository:**
https://github.com/2026-spring-comp-705-805/project-ava-oliver

**GitHub Repository (clone URL):**
https://github.com/2026-spring-comp-705-805/project-ava-oliver.git

**GitHub Project Management Board:**
https://github.com/2026-spring-comp-705-805/project-ava-oliver

**Local Runtime Environment Setup:**

The project requires Python 3.10 or higher. To set up the local environment, clone
the repository and install the required dependencies:

```bash
git clone https://github.com/2026-spring-comp-705-805/project-ava-oliver.git
cd project-ava-oliver
pip install flask sqlalchemy pytest
```

To run the original CLI application:
```bash
cd agritrend/src
python main.py
```

To run the test suite:
```bash
cd agritrend
pytest tests/ -v
```

The Flask web application will be run from the project root once implemented in
Week 9 (3/20). The SQLite database (agritrend.db) is generated by running the
one-time migration script (migrate.py), which reads the source CSV from the data/
directory and populates the database.

---

# Development Activities, Deliverables, and Ownership

## Week 7 (3/6 - 3/10)

This week focuses on project planning and design. The team will finalize the project
name (Agritrend), produce all design outline documents. This includes the system
sequence diagram (precreated). Initial exploration of the preexisting codebase will
help identify which components such as DataAnalyzer, Trend, Metric, DataPoint may be
reused in the web app and which preexisting functions such as DataLoader and
AgricultureRecord dataclass may be replaced or refined by database queries.

- Decide on Name — **Both**
- Draft design documents (class diagram, domain model, system sequence diagram) — **Both**
- Write and submit project outline — **Both**
- Explore codebase to identify reusable vs. replaceable components — **Oliver**

## Week 8 (3/13 - 3/17)

This week's main focus will be formatting consistent data modeling as well as HTML
mockups. Our team will design and create agritrend.db, which will contain three main
tables: records (program, year, state, county, commodity, data_item, value, unit),
users (id, username, hashed_password, email, created_at), and dashboard_items (id,
user_id, commodity, state). Oliver and Ava will form a one-time migration script
(migrate.py), which will be used to parse through the existing CSV using the current
DataLoader and insert every AgricultureRecord into the records table. The team will
also produce static HTML mockups for at least five pages including:

- Landing Page: The public-facing intro page before a user logs in. It should include
  the Agritrend logo + slogan, a brief description of what the platform does, a "Get
  Started" or "Sign Up" button, and maybe a preview chart or screenshot to show what
  the dashboard looks like.
- Login: A simple webpage with fields for username and password. If time allows we
  will add a "forgot password" link.
- Register: Similar to login but with fields for username, email, password, and
  confirm password. A submit button and a link back to login if you already have an
  account.
- Dashboard: This will be the main modular page after logging in. It should show all
  the commodities the user is currently tracking as individual Highcharts line graphs.
  There should also be an "Add/Delete Commodity" button that lets the user search for
  a commodity to pin on the dashboard. It should also show the user's name and a
  summary of their top 5 growing/declining tracked items at the top similar to the
  original program's set up.
- Search: Page where any user can explore the full dataset without it being tied to
  their personal dashboard. Should have dropdowns or inputs for commodity name, state
  (ME/VT/NH), and year range.
- Admin Dash: This should have a login for the admin of the website to track and
  manage accounts. This will contain a list of accounts including usernames, emails,
  with the option to remove users.

Ownership:
- Design agritrend.db schema (records, users, dashboard_items tables) — **Oliver**
- Write migrate.py to parse CSV and populate records table — **Oliver**
- Produce static HTML mockups for all six pages — **Ava**
- Verify migration output using DB Browser or VS Code SQLite extension — **Both**

Updated Ownership
- Design agritrend.db schema (records, users, dashboard_items tables) — **Oliver**
- Write migrate.py to parse CSV and populate records table — **Oliver**
- Implement HTML templates and static css - **Ava**
- Get flask running and develop very basic layout and webpages - **Ava**
- Verify migration output using DB Browser or VS Code SQLite extension — **Both**


## Week 9 (3/20 - 3/24)

This week focuses on Flask setup and authentication. The team will create the Flask
application structure with separate blueprints for auth, dashboard, and search. A
.env file will be created storing the Flask secret key, Gmail address, Gmail app
password, and admin credentials. User registration, login, logout, and session
management will be implemented using Werkzeug password hashing and Flask-Login.
Flask routes will be stubbed out for all pages identified in the Week 8 mockups

Ownership
- Set up Flask application structure with auth, dashboard, and search — **Ava**
- Create .env file (Flask secret key, Gmail credentials, admin login) — **Oliver**
- Implement user registration, login, logout, and session management — **Oliver**
- Stub out all Flask routes for pages from Week 8 mockups — **Both**

Updated Ownership
- 


## Week 10 (3/27 - 3/31)

This week will mainly focus on Jinja2 templates and the Highcharts integration. The
team will convert the Week 8 HTML mockups into fully functional Jinja2 templates with
a shared base layout. Flask API routes will be built to return commodity trend data
via JSON, with endpoints such as /api/trend?commodity=CORN&state=MAINE. Highcharts
will be integrated on the dashboard as well as search pages in order to render line
charts from the given endpoints.

Ownership
- Convert Week 8 HTML mockups into Jinja2 templates with shared base layout — **Ava**
- Build Flask API routes returning commodity trend data as JSON — **Oliver**
- Integrate Highcharts on dashboard and search pages — **Both**

Updated Ownership
- Login functionality for user and admin - **Oliver**
- Set up .env file for sensitive information - **Oliver**
- Work on Flask Routes and running application with templates - **Ava**
- Complete Integration of main.py - **Ava**

## Week 11 (4/3 - 4/7)

This week focuses on the personalized dashboard and search tool. Users will be able
to add and remove commodities from their dashboard, with selections stored in the
dashboard_items table. The search page will replicate the CLI filtering behavior —
users can filter by commodity, state (MAINE, VERMONT, NEW HAMPSHIRE), and year range
(2018-2025), with results rendered as Highcharts line charts. Year-over-year and
overall percent change will both be surfaced in the UI.

Ownership
- Build add/remove commodity functionality, storing selections in dashboard_items — **Ava**
- Implement search page with commodity, state, and year range filtering — **Oliver**
- Surface overall and year-over-year percent change in search results UI — **Oliver**

Updated Ownership
- Set up password reset with email verification - **Oliver**
- Create Search Function with graphs - **Oliver**
- Search Function with filers, fix html - **Ava**
- Poster for presentation - **Ava**

## Week 12 (4/10 - 4/14)

This week's main goals will focus on the weekly emails and the admin login panel.
Potentially a 2FA login using smtplib for user registration. Along with this, the
potential for email highlights of top growing/declining commodities for tracked items.
An admin panel will be built allowing the admin user (credentials stored in .env) to
view all registered users and their dashboard configurations.

Ownership
- Implement weekly email digests via smtplib for tracked commodity summaries — **Oliver**
- Build admin panel to view and remove registered user accounts — **Ava**
- Explore 2FA email verification for user registration — **Both**

Updated Ownership ******needs update
- Dashboard - **Oliver**
- Graph Search function - **Oliver**
- Update html templates to relfect better front end - **Ava**
- Create template for email for password reset - **Ava**

## Week 13 (4/17 - 4/21)

This week focuses on testing, polish, and deployment preparation. The team will fix
bugs identified through end-to-end testing of all user flows (register, login, build
dashboard, search, receive email). UI responsiveness will be improved for mobile
screens. The application will be prepared for final demonstration, ensuring all core
features are functional and the database is populated with the full 2018-2025 dataset.

Ownership
- End-to-end testing of all user flows (register, login, dashboard, search, email) — **Both**
- Fix bugs and polish UI responsiveness for mobile screens — **Ava**
- Ensure database is fully populated and app is ready for final demonstration — **Oliver**

Updated Ownership  ********needs update
- Prepare for presentation - **Both**
- 
---

# Additional Ideas
  - Password reset via email
  - Public vs. private dashboard sharing (shareable links)
  - Export dashboard data as PDF or CSV
  - Mobile-friendly responsive design
  - Commodity alerts (email if a tracked item crosses a threshold)
  - About/methodology page explaining data sources and trend calculations
  - User-specific notes/annotations on tracked commodities
  - Comparison view overlaying two commodities on the same chart
  - Landing/marketing page before login explaining what Agritrend does