from flask import Flask, request, redirect, render_template_string
from prometheus_client import Counter, Gauge, Histogram, generate_latest, CONTENT_TYPE_LATEST
import time

app = Flask(__name__)

# -----------------------------
# In-Memory Vote Storage
# -----------------------------
votes = {
    "modi": 0,
    "gandhi": 0
}

# -----------------------------
# Prometheus Metrics
# -----------------------------

# Total votes
vote_counter = Counter(
    "votes_total",
    "Total votes cast",
    ["candidate"]
)

# Total HTTP Requests
request_counter = Counter(
    "http_requests_total",
    "Total HTTP Requests",
    ["method", "endpoint"]
)

# Active Users (simulated)
active_users = Gauge(
    "active_users",
    "Current active users"
)

# Vote processing time
vote_duration = Histogram(
    "vote_duration_seconds",
    "Time taken to process a vote"
)


# -----------------------------
# Home Page
# -----------------------------
@app.route("/")
def home():

    request_counter.labels(method="GET", endpoint="/").inc()

    html = """
    <!DOCTYPE html>
    <html>

    <head>
        <title>Voting App</title>

        <style>

        body{
            font-family:Arial;
            background:#f5f5f5;
            text-align:center;
            padding-top:50px;
        }

        .box{
            background:white;
            width:500px;
            margin:auto;
            padding:30px;
            border-radius:10px;
            box-shadow:0 0 10px #ccc;
        }

        button{
            padding:15px 40px;
            margin:10px;
            font-size:18px;
            cursor:pointer;
        }

        h1{
            color:#333;
        }

        </style>

    </head>

    <body>

        <div class="box">

            <h1>🗳 Voting Application</h1>

            <h2>Current Votes</h2>

            <h3>🟠 Narendra Modi : {{modi}}</h3>

            <h3>🔵 Rahul Gandhi : {{gandhi}}</h3>

            <form action="/vote/modi" method="post">
                <button>Vote Modi</button>
            </form>

            <form action="/vote/gandhi" method="post">
                <button>Vote Gandhi</button>
            </form>

        </div>

    </body>

    </html>
    """

    return render_template_string(
        html,
        modi=votes["modi"],
        gandhi=votes["gandhi"]
    )


# -----------------------------
# Vote Endpoint
# -----------------------------
@app.route("/vote/<candidate>", methods=["POST"])
def vote(candidate):

    start = time.time()

    request_counter.labels(
        method="POST",
        endpoint="/vote"
    ).inc()

    active_users.inc()

    time.sleep(0.2)

    if candidate in votes:

        votes[candidate] += 1

        vote_counter.labels(
            candidate=candidate
        ).inc()

    active_users.dec()

    vote_duration.observe(
        time.time() - start
    )

    return redirect("/")


# -----------------------------
# Metrics Endpoint
# -----------------------------
@app.route("/metrics")
def metrics():

    return generate_latest(), 200, {
        "Content-Type": CONTENT_TYPE_LATEST
    }


# -----------------------------
# Run
# -----------------------------
if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=5000
    )