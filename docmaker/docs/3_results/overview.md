# Results

Every result is a table saved as Parquet with its schema, and drawn as a chart
by a separate program. Open a result to see one of its charts; open a chart to
see it full screen.

=== "Flux queries"

    ??? result "Query 1 · Average temperature by season"
        One row per city and season; a bar chart for each city.

        <figure class="dm-figure" markdown>
        ![Average temperature by season, Montreal](images/q1_Montreal.png)
        <figcaption>Average temperature by season in Montreal.</figcaption>
        </figure>

    ??? result "Query 2 · Daily humidity variation in a month"
        One row per city and day of November 2012: minimum, maximum and their
        difference; a line chart for each city.

        <figure class="dm-figure" markdown>
        ![Daily humidity variation, Dallas](images/q2_Dallas.png)
        <figcaption>Daily humidity variation in Dallas, November 2012.</figcaption>
        </figure>

    ??? result "Query 3 · Rainiest day of 2017 (also per season)"
        One row per city: its rainiest day and the hours of rain; a bar chart
        with all the cities.

        <figure class="dm-figure" markdown>
        ![Rainiest summer day of 2017 by city](images/q3_summer.png)
        <figcaption>Hours of rain on the rainiest summer day of 2017, per city.</figcaption>
        </figure>

    ??? result "Query 4 · Monthly temperature and its trend"
        Four tables: monthly averages, the trend of each city and month over
        the years, and the cities with the most growing and declining months;
        a line chart for each city and month.

        <figure class="dm-figure" markdown>
        ![Average January temperature, Atlanta](images/q4_Atlanta_January.png)
        <figcaption>Average January temperature in Atlanta, 2013 – 2017.</figcaption>
        </figure>

    ??? result "Query 5 · Annual humidity and its extremes (also per season)"
        Three tables: the annual average of each city, and the most and least
        humid city of each year; a bar chart for each year.

        <figure class="dm-figure" markdown>
        ![Annual average humidity, 2015](images/q5_2015.png)
        <figcaption>Annual average humidity of each city in 2015.</figcaption>
        </figure>

=== "Incremental clustering"

    ??? result "Recurring temperatures · Canada, winter"
        Four clusters, fed to the same model one year at a time: each line is
        the centroid of a cluster across the years.

        <figure class="dm-figure" markdown>
        ![Winter temperature clusters, Canada](images/clusters_Canada_winter.png)
        <figcaption>Winter temperatures in Canada: the four recurring values from 2012 to 2017.</figcaption>
        </figure>

    ??? result "Recurring humidity · Israel, summer"
        The measurement is part of the request: the same code clusters
        humidity with no change.

        <figure class="dm-figure" markdown>
        ![Summer humidity clusters, Israel](images/clusters_humidity_Israel_summer.png)
        <figcaption>Summer humidity in Israel: the four recurring values from 2012 to 2017.</figcaption>
        </figure>
