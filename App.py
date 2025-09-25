from flask import Flask, jsonify
from flask_cors import CORS
import requests
from bs4 import BeautifulSoup
import urllib.parse
import time

app = Flask(__name__)
CORS(app)

# -----------------------------
# Search topics for news
# -----------------------------
SEARCH_TERMS = [
    "Indian startup ecosystem news",
    "latest startup funding India",
    "seed funding rounds India",
    "Series A funding India",
    "new Indian unicorns 2025",
    "startup acquisitions India",
    "Make in India startups",
    "Fintech startups India",
    "Edtech innovations India",
    "Healthtech sector growth India",
    "Agritech in India",
    "SaaS companies funding India",
    "D2C brands India news",
    "Gaming startups India",
    "EV startups India",
    "DeepTech India",
    "GreenTech innovations India",
    "Startup funding Bangalore",
    "Tech startups Mumbai",
    "Gurgaon startup news",
    "Hyderabad T-Hub startups",
    "Venture Capital India trends",
    "Angel investors India",
    "Startup India policy updates"
]
topic_index = 0

# -----------------------------
# Scrape Google News by topic (fast version)
# -----------------------------
def scrape_news_by_topic(topic):
    BASE_URL = "https://news.google.com"
    encoded_topic = urllib.parse.quote_plus(topic)
    timestamp = int(time.time())
    URL = f"{BASE_URL}/search?q={encoded_topic}&hl=en-IN&gl=IN&ceid=IN%3Aen&_={timestamp}"

    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) '
                      'AppleWebKit/537.36 (KHTML, like Gecko) '
                      'Chrome/91.0.4472.124 Safari/537.36'
    }

    articles_data = []
    try:
        response = requests.get(URL, headers=headers, timeout=8)
        response.raise_for_status()
        soup = BeautifulSoup(response.text, 'html.parser')

        articles = soup.find_all('article', limit=8)
        for article in articles:
            link_tag = article.find('a', href=True)
            headline = link_tag.text if link_tag else "No headline found"

            if link_tag and link_tag['href'].startswith('.'):
                full_link = f"{BASE_URL}{link_tag['href'][1:]}"
            else:
                full_link = "No link found"

            # Use Google News thumbnail only
            img_tag = article.find('img')
            article_img = img_tag['src'] if img_tag and img_tag.has_attr('src') else None

            articles_data.append({
                "id": full_link,
                "img": article_img,
                "url": full_link,
                "headline": headline,
                "height": 420
            })

    except Exception as e:
        print(f"Error: Could not retrieve the webpage. Details: {e}")

    return articles_data

# -----------------------------
# API route to fetch live news (updates on every refresh)
# -----------------------------
@app.route("/api/news")
def api_news():
    global topic_index
    topic = SEARCH_TERMS[topic_index]
    topic_index = (topic_index + 1) % len(SEARCH_TERMS)
    news = scrape_news_by_topic(topic)
    return jsonify(news)

# -----------------------------
# Frontend route
# -----------------------------
@app.route("/")
def home():
    return """
    <!DOCTYPE html>
    <html>
    <head>
        <title>Indian Startup News</title>
        <style>
            body { font-family: Arial; background:#f4f4f4; padding:20px; }
            .card-container { display:flex; flex-wrap:wrap; gap:20px; }
            .card { background:white; border-radius:10px; width:300px; overflow:hidden; cursor:pointer; display:flex; flex-direction:column; transition:transform 0.2s; box-shadow:0 4px 8px rgba(0,0,0,0.1);}
            .card:hover { transform:scale(1.02); }
            .card img { width:100%; height:180px; object-fit:cover; }
            .card-content { padding:15px; flex-grow:1; }
            .card h3 { font-size:18px; margin:0; }

            .modal { display:none; position:fixed; z-index:1000; left:0; top:0; width:100%; height:100%; overflow:auto; background:rgba(0,0,0,0.7);}
            .modal-content { background:white; margin:10% auto; padding:20px; border-radius:10px; width:80%; max-width:600px; position:relative;}
            .modal img { width:100%; height:auto; margin-bottom:15px;}
            .close { position:absolute; top:10px; right:20px; font-size:28px; font-weight:bold; cursor:pointer;}
            .read-more-btn { display:inline-block; padding:10px 15px; margin-top:10px; background:#007BFF; color:white; text-decoration:none; border-radius:5px;}
            .read-more-btn:hover { background:#0056b3; }
        </style>
    </head>
    <body>
        <h1>Latest Indian Startup News</h1>
        <div class="card-container" id="news-container"></div>

        <div id="news-modal" class="modal">
            <div class="modal-content">
                <span class="close" id="modal-close">&times;</span>
                <img id="modal-img" src="" alt="Article Image">
                <h2 id="modal-headline"></h2>
                <a id="modal-link" class="read-more-btn" href="" target="_blank">Read Full Article</a>
            </div>
        </div>

        <script>
            async function fetchNews() {
                try {
                    const res = await fetch('/api/news');
                    const news = await res.json();
                    const container = document.getElementById('news-container');
                    container.innerHTML = '';
                    news.forEach(article => {
                        const card = document.createElement('div');
                        card.className = 'card';
                        card.innerHTML = `<img src="${article.img || 'https://via.placeholder.com/300x180?text=No+Image'}" alt="Article Image">
                                          <div class="card-content"><h3>${article.headline}</h3></div>`;
                        card.addEventListener('click', () => openModal(article));
                        container.appendChild(card);
                    });
                } catch (err) {
                    console.error('Error fetching news:', err);
                }
            }

            function openModal(article) {
                document.getElementById('modal-img').src = article.img || 'https://via.placeholder.com/300x180?text=No+Image';
                document.getElementById('modal-headline').textContent = article.headline;
                document.getElementById('modal-link').href = article.url;
                document.getElementById('news-modal').style.display = 'block';
            }

            document.getElementById('modal-close').addEventListener('click', () => {
                document.getElementById('news-modal').style.display = 'none';
            });

            window.addEventListener('click', (e) => {
                if (e.target === document.getElementById('news-modal')) {
                    document.getElementById('news-modal').style.display = 'none';
                }
            });

            // Fetch fresh news every page load
            fetchNews();
        </script>
    </body>
    </html>
    """

# -----------------------------
# Run app
# -----------------------------
if __name__ == "__main__":
    app.run(debug=True)
