from flask import Flask, render_template, request
import os
import base64
from werkzeug.utils import secure_filename
import requests
from urllib.parse import urlparse
import face_recognition

from scraper.instagram_scraper import download_instagram_profile_pic
from scraper.facebook_scraper import download_facebook_profile_pic

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = 'static/uploads'
app.config['SCRAPED_FOLDER'] = 'static/scraped'

SERPAPI_KEY = "bd2721399a821ba252e27a2f81c6c996e33588379dae9bf66bf784f6049f1f7f"

# Create folders if not exist
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
os.makedirs(app.config['SCRAPED_FOLDER'], exist_ok=True)


def filter_instagram_profiles(urls):
    """Return only Instagram profile URLs (no reels/posts/tv)."""
    clean_urls = []
    for url in urls:
        parsed = urlparse(url)
        if "instagram.com" not in parsed.netloc:
            continue
        parts = parsed.path.strip("/").split("/")
        if len(parts) == 1 and parts[0] != "":
            clean_urls.append(f"https://www.instagram.com/{parts[0]}/")
    return clean_urls


def filter_facebook_profiles(urls):
    """Return only valid Facebook profile/page URLs (ignore posts/groups/events)."""
    clean_urls = []
    for url in urls:
        parsed = urlparse(url)
        if "facebook.com" not in parsed.netloc:
            continue
        parts = parsed.path.strip("/").split("/")
        if parts and parts[0] not in ["groups", "events", "watch", "pages", "marketplace"]:
            clean_urls.append(f"https://www.facebook.com/{parts[0]}/")
    return clean_urls


def search_social_links(query):
    """Search Google using SerpAPI and return filtered social media links."""
    url = "https://serpapi.com/search.json"
    params = {
        "engine": "google",
        "q": query,
        "api_key": SERPAPI_KEY
    }
    response = requests.get(url, params=params)
    data = response.json()

    links = []
    if "organic_results" in data:
        for result in data["organic_results"]:
            link = result.get("link", "")
            if any(social in link for social in ["facebook.com", "instagram.com", "twitter.com", "linkedin.com"]):
                links.append(link)

    insta_links = filter_instagram_profiles([l for l in links if "instagram.com" in l])
    fb_links = filter_facebook_profiles([l for l in links if "facebook.com" in l])
    other_links = [l for l in links if not any(s in l for s in ["facebook.com", "instagram.com"])]

    return insta_links + fb_links + other_links


def compare_faces(image1_path, image2_path, tolerance=0.6):
    """Compare two faces and return (is_match, distance)."""
    try:
        img1 = face_recognition.load_image_file(image1_path)
        img2 = face_recognition.load_image_file(image2_path)

        enc1 = face_recognition.face_encodings(img1)
        enc2 = face_recognition.face_encodings(img2)

        if not enc1 or not enc2:
            return None, None  # No face found

        distance = face_recognition.face_distance([enc1[0]], enc2[0])[0]
        is_match = distance < tolerance
        return is_match, float(distance)
    except Exception as e:
        print(f"Error in face comparison: {e}")
        return None, None


@app.route('/', methods=['GET', 'POST'])
def index():
    if request.method == 'POST':
        name = request.form['name']
        image = request.files['image']

        # Save uploaded image
        image_path = None
        if image and image.filename != '':
            filename = secure_filename(image.filename)
            image_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            image.save(image_path)

        # Perform search
        search_query = f"{name} site:facebook.com OR site:instagram.com OR site:twitter.com OR site:linkedin.com"
        social_links = search_social_links(search_query)

        scraped_results = []
        for link in social_links:
            try:
                scraped_image_path = None

                if "instagram.com" in link:
                    username_from_url = link.rstrip("/").split("/")[-1]
                    scraped_image_path = os.path.join(
                        app.config['SCRAPED_FOLDER'],
                        f"{name}_{username_from_url}_insta.jpg"
                    )
                    download_instagram_profile_pic(
                        profile_url=link,
                        save_path=scraped_image_path,
                        username="botskynet9",
                        password="1234BEgood@"
                    )

                elif "facebook.com" in link:
                    fb_username = link.rstrip("/").split("/")[-1]
                    scraped_image_path = os.path.join(
                        app.config['SCRAPED_FOLDER'],
                        f"{name}_{fb_username}_fb.jpg"
                    )
                    download_facebook_profile_pic(
                        profile_url=link,
                        save_path=scraped_image_path,
                        username="your_fb_username",
                        password="your_fb_password"
                    )

                # Compare faces if we have both images
                match, distance = (None, None)
                scraped_image_b64 = None
                if image_path and scraped_image_path and os.path.exists(scraped_image_path):
                    match, distance = compare_faces(image_path, scraped_image_path)
                    with open(scraped_image_path, "rb") as img_file:
                        scraped_image_b64 = base64.b64encode(img_file.read()).decode("utf-8")
                    try:
                        os.remove(scraped_image_path)  # delete after encoding
                        print(f"Deleted temporary file: {scraped_image_path}")
                    except Exception as e:
                        print(f"Error deleting file {scraped_image_path}: {e}")

                scraped_results.append({
                    "link": link,
                    "scraped_image_b64": scraped_image_b64,
                    "is_match": match,
                    "similarity_score": distance
                })

            except Exception as e:
                print(f"Error scraping {link}: {e}")

        return render_template(
            'results.html',
            name=name,
            image_path=image_path,
            links=social_links,
            scraped_results=scraped_results
        )

    return render_template('index.html')


if __name__ == '__main__':
    app.run(debug=True)
