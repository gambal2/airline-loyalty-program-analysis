# Airline Loyalty Program Analysis

Northern Lights Air gave new loyalty members extra points for three months in 2018. I used Python to check whether it worked: sign-ups rose 54% and loyalty members booked 46% more summer flights than the year before.

[View the project page](https://gambal2.github.io/airline-loyalty-program-analysis/) or open the [interactive dashboard](https://gambal2.github.io/airline-loyalty-program-analysis/loyalty_dashboard.html).

![Airline Loyalty Program Analysis](Airline_Loyalty_Program_Analysis_Thumbnail.png)

## The project

For this guided project I played the Lead Marketing Analyst at Northern Lights Air (NLA), a made-up Canadian airline. From February to April 2018, NLA offered new members 1.5x loyalty points on flights booked through the end of that year. Leadership wanted to know what it did for enrollments, cancellations and flights booked.

The data covers 16,737 members who joined between April 2012 and December 2018, plus their flights for 2017 and 2018. The brief is written for Power BI. I did the analysis in Python and wrote every measure in DAX as well, so it can move to Power BI later. I haven't run the DAX there yet.

The promotion signed up 971 members, against 629 in the same months of 2017. Loyalty members then booked 103,815 flights from June to August, up from 71,310. Promotion members were about 7% of the membership and booked 23% of those flights.

Some of that growth would have happened anyway. Flights by everyone else were up 12% too. The bonus points also ran right to the end of the data, so I can't say whether these members kept flying once the points stopped, or whether the offer paid for itself. I'd want both answers before running it again.

I also built an interactive dashboard, in both HTML and Python, where you can filter by enrollment type and switch between months, quarters and years.

**Tools:** Python, pandas, matplotlib, Plotly, Dash, DAX, HTML, CSS, JavaScript

## Objectives, tasks and how I solved them

### Objective 1: Prepare data for modeling

**Explore and QA the data, and ensure that column headers and data types are accurate**<br>
Two types were wrong: dates came in as text and cancellation dates as decimals. The keys were fine. Salary is blank for every College-educated member and negative for 20 others, but nothing here uses it, so I noted it and left it alone.

**Add columns to the Customer Loyalty History table to calculate the enrollment start of month and cancellation start of month**<br>
The file keeps the year and the month in separate columns. One small function joins them into the first day of that month, so 2014 and 7 become July 1, 2014. Members who never cancelled stay blank.

**Add a column to Customer Flight Activity to calculate the flight booked start of month**<br>
Same function, so all three dates follow the same rule.

**Add a binary column to Customer Loyalty History to flag if a customer has canceled**<br>
1 if there's a cancellation date, 0 if there isn't. Add up the column and you get the number of cancellations: 2,067.

![A member's year and month columns turned into dates](screenshots/212.png)

### Objective 2: Model and enhance data for analysis

**Build a data model to connect the Calendar, Customer Loyalty History and Customer Flight Activity tables via the "start of month" fields**<br>
In pandas these are joins, and I had the notebook check each one. If a member number repeated or a month was missing from the calendar, it would stop with an error.

**Create DAX measures to calculate total enrollments (based on loyalty number) and total flights booked (based on flight activity). BONUS: Create a measures table!**<br>
16,737 enrollments and 508,808 flights. The measures table has a row for each month and a column for each measure.

**Create measures to calculate total cancellations and net loyalty members (new - canceled)**<br>
A cancellation counts in the month it happened, not the month the member joined. Net members come to 14,670.

**Create a measure to calculate the running total of net loyalty members over time**<br>
The last month has to match the number of members who never cancelled. It does.

**Create measures to calculate flights booked by loyalty members (based on start of month) and flights booked by loyalty members the previous year**<br>
This one has a catch. 8,251 flights were booked by people who hadn't joined yet, so I only count a flight from the month the member enrolled. That gives 282,396 loyalty flights in 2018 and 218,161 in 2017.

![Data model showing how Loyalty Flights Booked uses the three tables](screenshots/213.png)

### Objective 3: Analyze loyalty program

**Insert line charts to show total enrollments and cancellations by month. What patterns or trends do you notice?**<br>
Enrollments sat at around 200 a month for years, then went to 295, 330 and 346 during the promotion. They didn't slump afterward. Cancellations have gone up every year as the program has grown.

**Insert column charts to show net loyalty members and the running total of net loyalty members by month. BONUS: Add a date hierarchy to show a yearly or quarterly view.**<br>
Net growth had slowed every year since 2013. In 2018 it came back to 2,365, just ahead of 2013's 2,354.

**Insert a line chart to show loyalty member flights booked for the current and previous year, trended by month. Adjust layout & formatting for clarity.**<br>
The two lines stay close until April. From May to August, 2018 runs 44% to 48% ahead.

**Insert a stacked column chart to show loyalty member flights booked by enrollment type, trended by month, and add a slicer to filter the page by enrollment type**<br>
Promotion members are their own layer in the chart. For the slicer, the dashboard has enrollment type buttons that filter the whole page.

![Flights per member in July 2018: 2.3 for Standard, 8.8 for promotion](screenshots/214.png)

### Final question: How would you summarize the promotion's impact to NLA leadership, in terms of enrollment volume and loyalty flights booked?

**Sign-ups rose 54% and summer loyalty flights rose 46%, both against 2017.** Promotion members account for 74% of the extra summer flights. On average, each one booked about four times as many as a Standard member. They didn't leave any faster either: 11.8% had cancelled by December, compared with 12.1% of the people who joined in the same months of 2017.

### Interactive dashboard

![Interactive dashboard](screenshots/215.png)

## Files

| File | What it is |
|---|---|
| `Airline_Loyalty_Program.ipynb` | The full analysis, with outputs and DAX |
| `loyalty_dashboard.html` | Interactive dashboard, opens in a browser |
| `loyalty_dashboard.py` | The same dashboard in Python (Dash) |
| `index.html` | The project page |
| `build_html.py`, `build_showcase.py` | Scripts that build the two HTML pages |
| `Airline+Loyalty+Program.zip` | The data, with a data dictionary |

## Run it

Unzip `Airline+Loyalty+Program.zip` into this folder first, so the CSV files sit beside the notebook.

```bash
pip install -r requirements.txt
python loyalty_dashboard.py
```

Then open http://127.0.0.1:8052.

## Data

Loyalty program data for a fictitious airline, from the [Maven Analytics dataset](https://maven-datasets.s3.amazonaws.com/Airline+Loyalty+Program/Airline+Loyalty+Program.zip). This was a guided project.
