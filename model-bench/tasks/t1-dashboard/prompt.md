Build an operations dashboard for "Northwind Logistics" as ONE self-contained file: `index.html` in the current directory.

Data: use `data.json` in this folder. Embed the data inside index.html (the page must work when opened directly from disk, no fetch).

Hard constraints:
- No external resources at all: no CDN scripts, no web fonts, no images from the network. Vanilla HTML/CSS/JS only. Draw charts yourself (SVG or canvas).
- Must work at desktop width (1440px) and phone width (390px) without horizontal scrolling.
- No JavaScript errors in the console.

The dashboard must have these 4 widgets. Put the attribute `data-widget` on the outer element of each one, with the values shown:
1. `data-widget="kpis"`: 4 KPI cards for the current year: total revenue, total orders, on-time delivery %, average order value (revenue / orders). Each card also shows the change vs the previous year.
2. `data-widget="trend"`: monthly revenue line chart, current year vs previous year (2 series, 12 months), with a legend.
3. `data-widget="regions"`: orders by region as a bar chart.
4. `data-widget="orders"`: table of the recent orders (all rows) with status badges, sortable by clicking the column headers, and a `<select>` filter by status (option "All" plus each status).

Make it look like a polished, professional product: good visual hierarchy, spacing, typography, color and data clarity.
When you finish, reply with one short sentence. Do not ask questions.
