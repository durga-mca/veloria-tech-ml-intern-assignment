# Veloria Tech ML Internship Assignment

**Name:S. Durga Devi  
**Role Applied: AI / ML Engineering Intern  
**Submission:  Task 1 (Web Scraping) + Task 2 (ML Model)

---

## What I Built

### Task 1 — Web Scraper
I wrote a Python script that visits HowStat.com and automatically collects
IPL match data for CSK vs RCB matches. The script collects match date, teams,
venue, result, top scorer and their runs. All data is saved to a CSV file.

### Task 2 — Machine Learning Model
I used a Kaggle IPL dataset to build a Logistic Regression model that predicts
whether the toss winner will also win the match. I created features from match
conditions like toss decision, city size, and season timing.

---

## Files in This Repository

| File | Description |
|---|---|
| `scraper.py` | Web scraper that collects CSK vs RCB match data from HowStat.com |
| `match_data.csv` | Output CSV file with 10 matches collected by the scraper |
| `model.py` | Machine learning model that predicts IPL match winners |
| `IPL MATCHES DATASET.csv` | Kaggle dataset used for Task 2 |
| `README.md` | This file |

---

## How to Run

### Step 1 — Install the required libraries

Open your terminal and run this command once:

```
pip install requests beautifulsoup4 pandas scikit-learn
```

### Step 2 — Run the scraper (Task 1)

Make sure you have an internet connection, then run:

```
python scraper.py
```

This will visit HowStat.com, collect 10 CSK vs RCB matches and save them to
`match_data.csv` in the same folder.

### Step 3 — Run the ML model (Task 2)

Make sure `IPL MATCHES DATASET.csv` is in the same folder as `model.py`, then run:

```
python model.py
```

This will load the dataset, create features, train the model and print the
accuracy score, F1 score and confusion matrix.

---

## Task 1 — Scraper Results

The scraper successfully collected 10 CSK vs RCB IPL matches from HowStat.com.

Sample of collected data:

| Match Date | Team 1 | Team 2 | Venue | Result | Top Scorer | Top Scorer Runs |
|---|---|---|---|---|---|---|
| 25/04/2021 | Chennai Super Kings | Royal Challengers Bengaluru | Wankhede Stadium | CSK won by 69 runs | Ravindra Jadeja | 62 |
| 12/04/2022 | Chennai Super Kings | Royal Challengers Bengaluru | Dr DY Patil Sports Academy | CSK won by 23 runs | Shivam Dube | 95 |
| 17/04/2023 | Chennai Super Kings | Royal Challengers Bengaluru | M Chinnaswamy Stadium | CSK won by 8 runs | Devon Conway | 83 |

  CSV columns:
- Match Date
- Team 1
- Team 2
- Venue
- Result
- Top Scorer
- Top Scorer Runs

---

## Task 2 — ML Model Results

Algorithm used:  Logistic Regression  
Why I chose it:  It is the simplest algorithm for yes or no type predictions.
Since I am predicting win or loss (two outcomes), Logistic Regression is the
best starting point for a beginner.

Features I used:

| Feature | Meaning |
|---|---|
| toss_bat | Did the toss winner choose to bat? (1=yes, 0=no) |
| big_city | Is the match in a major IPL city like Mumbai or Chennai? (1=yes, 0=no) |
| early_season | Is this match in the first half of the season? (1=yes, 0=no) |

Target:  Did the toss winner also win the match? (1=yes, 0=no)

**Results:**

| Metric | Score |
|---|---|
| Accuracy Score | 0.54 |
| F1 Score | 0.55 |

Confusion Matrix:
```
[[35  37]
 [33  46]]
```

- Correctly predicted toss winner lost: 35
- Correctly predicted toss winner won: 46
- Wrong predictions: 70

Note on accuracy:  The accuracy is around 54% which is realistic. In my
first attempt I got 100% accuracy but I learned that was wrong because I was
using features calculated from the match result itself. I fixed this by only
using features that are known before the match starts.

---

## Libraries Used

| Library | Purpose |
|---|---|
| requests | To download webpages in the scraper |
| beautifulsoup4 | To read and navigate HTML from the website |
| pandas | To organise data into tables and save as CSV |
| scikit-learn | For the Logistic Regression model and evaluation metrics |
| time | To add delay between scraper requests |

---

## Challenges I Faced

Task 1:
- The website was blocking my requests at first. I fixed this by adding a
  User-Agent header to make the request look like it came from a real browser.
- The scorecard links on the page were relative URLs like
  `MatchScorecard.asp?MatchCode=1034`. I had to manually add the full website
  path in front to make them work.
- After dropping rows with missing data, my loop was crashing because the
  row index numbers had gaps. I fixed this using `reset_index()`.

Task 2:
- My first version of the model gave 100% accuracy which seemed too good.
  After research I understood this was data leakage — I was using features
  that were derived from the result column itself. I removed those features
  and rebuilt the model using only pre-match information.

---

## What I Learned

- How to send HTTP requests and parse HTML using BeautifulSoup
- How to handle real websites that block automated requests
- The difference between features and target in machine learning
- What data leakage is and why it causes incorrect results
- How to evaluate a model using accuracy, F1 score and confusion matrix

---

Submitted by Durga Devi — Veloria Tech ML Internship Assignment
