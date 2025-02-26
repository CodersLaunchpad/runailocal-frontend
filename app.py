from flask import Flask, render_template

app = Flask(__name__)

# Dummy data for demonstration
popular_news = [
    {
        "title": "Self-Evolved",
        "image": "earth.png",
        "excerpt": "Explore the new wave of AI-driven personalization and self-adaptive systems.",
        "date": "June 27, 2024",
        "read_time": "10 Minutes To Read"
    },
    {
        "title": "Cognitive Tech",
        "image": "earth.png",
        "excerpt": "AI in cognitive technologies is reshaping how we interact with data.",
        "date": "June 27, 2024",
        "read_time": "10 Minutes To Read"
    },
    {
        "title": "Dev",
        "image": "earth.png",
        "excerpt": "Developers are leveraging AI to automate repetitive coding tasks.",
        "date": "June 27, 2024",
        "read_time": "10 Minutes To Read"
    },
    {
        "title": "NLP",
        "image": "earth.png",
        "excerpt": "Natural Language Processing is bridging the gap between humans and machines.",
        "date": "June 27, 2024",
        "read_time": "10 Minutes To Read"
    },
    # ... add more items as needed
]

categories = ["AI News", "General", "Dev", "NLP", "Robotics", "Cognitive Tech", "Self-Evolved"]

@app.route("/")
def home():
    return render_template(
        "index.html",
        popular_news=popular_news,
        categories=categories
    )

if __name__ == "__main__":
    app.run(debug=True, port=5050)