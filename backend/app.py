import os
import requests
from flask import Flask, redirect, request, session, url_for, jsonify
from flask_cors import CORS
from dotenv import load_dotenv
import urllib.parse
from datetime import datetime, timedelta

# Load environment variables
load_dotenv(dotenv_path='./backend/.env')

app = Flask(__name__)
app.secret_key = os.urandom(24)
CORS(app, supports_credentials=True)

# --- Instagram API Configuration ---
INSTAGRAM_APP_ID = os.getenv('INSTAGRAM_APP_ID')
INSTAGRAM_APP_SECRET = os.getenv('INSTAGRAM_APP_SECRET')
REDIRECT_URI = os.getenv('REDIRECT_URI')

# Facebook/Instagram Graph API URLs
FB_AUTH_URL = 'https://www.facebook.com/v15.0/dialog/oauth'
GRAPH_API_URL = 'https://graph.facebook.com/v15.0'

# --- Helper Functions ---
def get_user_long_lived_access_token(short_lived_token):
    """Exchanges a short-lived token for a long-lived one."""
    url = f"{GRAPH_API_URL}/oauth/access_token"
    params = {
        'grant_type': 'fb_exchange_token',
        'client_id': INSTAGRAM_APP_ID,
        'client_secret': INSTAGRAM_APP_SECRET,
        'fb_exchange_token': short_lived_token
    }
    response = requests.get(url, params=params)
    if response.status_code == 200:
        return response.json().get('access_token')
    return None

def get_instagram_business_account_id(access_token):
    """Gets the user's Instagram Business Account ID linked to their Facebook Page."""
    # First, get user's pages
    pages_url = f"{GRAPH_API_URL}/me/accounts?access_token={access_token}"
    pages_response = requests.get(pages_url)
    if pages_response.status_code != 200:
        return None

    pages = pages_response.json().get('data')
    if not pages:
        return None

    # Assume the first page is the one linked to Instagram
    page_id = pages[0]['id']

    # Get the Instagram Business Account ID
    ig_account_url = f"{GRAPH_API_URL}/{page_id}?fields=instagram_business_account&access_token={access_token}"
    ig_response = requests.get(ig_account_url)
    if ig_response.status_code == 200:
        return ig_response.json().get('instagram_business_account', {}).get('id')
    return None

# --- Auth Routes ---
@app.route('/login')
def login():
    """Redirects the user to Facebook's authorization page for Instagram."""
    scope = 'instagram_basic,instagram_manage_insights,pages_show_list,pages_read_engagement'
    auth_params = {
        'client_id': INSTAGRAM_APP_ID,
        'redirect_uri': REDIRECT_URI,
        'scope': scope,
        'response_type': 'code'
    }
    return redirect(f"{FB_AUTH_URL}?{urllib.parse.urlencode(auth_params)}")

@app.route('/callback')
def callback():
    """Handles the callback from Facebook after authorization."""
    code = request.args.get('code')
    if not code:
        return "Error: Missing authorization code.", 400

    # Exchange code for a short-lived access token
    token_url = f"{GRAPH_API_URL}/oauth/access_token"
    token_params = {
        'client_id': INSTAGRAM_APP_ID,
        'client_secret': INSTAGRAM_APP_SECRET,
        'redirect_uri': REDIRECT_URI,
        'code': code
    }
    response = requests.get(token_url, params=token_params)
    if response.status_code != 200:
        return f"Error getting access token: {response.text}", 500

    short_lived_token = response.json().get('access_token')

    # Exchange for a long-lived token
    long_lived_token = get_user_long_lived_access_token(short_lived_token)
    if not long_lived_token:
        return "Error: Could not retrieve long-lived access token.", 500

    session['instagram_access_token'] = long_lived_token

    # Get and store the Instagram Business Account ID
    ig_user_id = get_instagram_business_account_id(long_lived_token)
    if not ig_user_id:
        # Clear session and redirect with an error
        session.clear()
        return redirect('http://localhost:8000?error=no_business_account')

    session['instagram_business_account_id'] = ig_user_id

    return redirect('http://localhost:8000')

@app.route('/api/check_auth')
def check_auth():
    return jsonify({'logged_in': 'instagram_access_token' in session})

@app.route('/logout')
def logout():
    session.clear()
    return redirect('http://localhost:8000')

# --- API Endpoints ---
@app.route('/api/kpis', methods=['GET'])
def get_kpis():
    if 'instagram_access_token' not in session:
        return jsonify({'error': 'Not authenticated'}), 401

    access_token = session['instagram_access_token']
    ig_user_id = session['instagram_business_account_id']

    # Get followers count
    user_url = f"{GRAPH_API_URL}/{ig_user_id}?fields=followers_count,media_count&access_token={access_token}"
    user_response = requests.get(user_url)
    user_data = user_response.json()
    followers_count = user_data.get('followers_count', 0)

    # Get media data for engagement calculation
    media_url = f"{GRAPH_API_URL}/{ig_user_id}/media?fields=like_count,comments_count&limit=50&access_token={access_token}"
    media_response = requests.get(media_url)
    media_data = media_response.json().get('data', [])

    total_likes = sum(item.get('like_count', 0) for item in media_data)
    total_comments = sum(item.get('comments_count', 0) for item in media_data)
    media_count = len(media_data)

    avg_likes = total_likes / media_count if media_count > 0 else 0
    avg_comments = total_comments / media_count if media_count > 0 else 0

    # Engagement rate formula: ((Likes + Comments) / Followers) / Media Count
    engagement_rate = ((total_likes + total_comments) / followers_count) / media_count * 100 if followers_count > 0 and media_count > 0 else 0

    return jsonify({
        'total_followers': followers_count,
        'engagement_rate': round(engagement_rate, 2),
        'avg_likes': round(avg_likes, 2),
        'avg_comments': round(avg_comments, 2)
    })

@app.route('/api/follower_growth', methods=['GET'])
def get_follower_growth():
    if 'instagram_access_token' not in session:
        return jsonify({'error': 'Not authenticated'}), 401

    access_token = session['instagram_access_token']
    ig_user_id = session['instagram_business_account_id']

    # Get daily follower count for the last 30 days
    since = (datetime.now() - timedelta(days=30)).strftime('%Y-%m-%d')
    until = datetime.now().strftime('%Y-%m-%d')

    insights_url = f"{GRAPH_API_URL}/{ig_user_id}/insights?metric=follower_count&period=day&since={since}&until={until}&access_token={access_token}"
    insights_response = requests.get(insights_url)

    if insights_response.status_code != 200:
        return jsonify([])

    insights_data = insights_response.json().get('data', [])
    if not insights_data or not insights_data[0].get('values'):
        return jsonify([])

    growth_data = [{'date': item['end_time'].split('T')[0], 'followers': item['value']} for item in insights_data[0]['values']]

    return jsonify(growth_data)

@app.route('/api/best_performing_posts', methods=['GET'])
def get_best_performing_posts():
    if 'instagram_access_token' not in session:
        return jsonify({'error': 'Not authenticated'}), 401

    access_token = session['instagram_access_token']
    ig_user_id = session['instagram_business_account_id']

    media_url = f"{GRAPH_API_URL}/{ig_user_id}/media?fields=like_count,comments_count,permalink&limit=25&access_token={access_token}"
    media_response = requests.get(media_url)
    media_data = media_response.json().get('data', [])

    # Calculate engagement for each post
    for post in media_data:
        post['engagement'] = post.get('like_count', 0) + post.get('comments_count', 0)

    # Sort by engagement and get the top 5
    sorted_media = sorted(media_data, key=lambda x: x['engagement'], reverse=True)[:5]

    # Format for the chart
    chart_data = [{'post_url': post['permalink'], 'likes': post.get('like_count', 0), 'comments': post.get('comments_count', 0)} for post in sorted_media]

    return jsonify(chart_data)

if __name__ == '__main__':
    app.run(debug=True, port=5001)
