import pandas as pd
import numpy as np
import re
import warnings
warnings.filterwarnings("ignore")
# NLP
import nltk
from nltk.corpus import stopwords
from nltk.stem import WordNetLemmatizer
# TF-IDF
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from sentence_transformers import SentenceTransformer
# LOAD DATA
df = pd.read_csv("cleaned_product_data.csv")
df = df.loc[:, ~df.columns.str.contains('^Unnamed')]
# CLEAN TEXT
lemmatizer = WordNetLemmatizer()
stop_words = set(stopwords.words('english'))
def clean_text(text):
    text = str(text).lower()
    corrections = {
        "microwaveoven": "microwave oven",
        "mixergrinder": "mixer grinder",
        "mixiegrinder": "mixer grinder",
        "washingmachine": "washing machine",
        "airconditioner": "air conditioner"
    }
    for k, v in corrections.items():
        text = text.replace(k, v)
    text = re.sub(r'[^a-z0-9\s]', ' ', text)
    words = text.split()
    words = [lemmatizer.lemmatize(w) for w in words if w not in stop_words]
    return " ".join(words)
# TEXT COLUMNS
text_columns = [
    'product_name',
    'brand',
    'description',
    'feature',
    'context_tag',
    'product_catalog'
]
for col in text_columns:
    if col in df.columns:
        df[col + "_clean"] = df[col].apply(clean_text)
    else:
        df[col + "_clean"] = ""
# COMBINED TEXT
df['combined_text'] = (
    df['product_name_clean'].fillna('') + " " +
    df['brand_clean'].fillna('') + " " +
    df['description_clean'].fillna('') + " " +
    df['feature_clean'].fillna('') + " " +
    df['context_tag_clean'].fillna('') + " " +
    df['product_catalog_clean'].fillna('')
)
df = df.drop_duplicates(subset=['combined_text']).reset_index(drop=True)
# TF-IDF
tfidf = TfidfVectorizer(ngram_range=(1,2), max_features=5000)
tfidf_matrix = tfidf.fit_transform(df['combined_text'])
bert_model = SentenceTransformer('all-MiniLM-L6-v2')
bert_embeddings = bert_model.encode(df['combined_text'].tolist(), show_progress_bar=True)
# PRODUCT TYPE KEYWORDS
product_type_keywords = {
"laptop":["laptop","notebook","macbook","ultrabook"],
"smartphone":["smartphone","mobile","android"],
"headset":["headset"],
"earbuds":["earbuds","earbud"],
"watch":["watch","smartwatch"],
"camera":["camera","dslr"],
"speaker":["speaker","bluetooth speaker"],
"tablet":["tablet","ipad"],
"vacuum cleaner":["vacuum cleaner","vacuum"],
"refrigerator":["refrigerator","fridge"],
"washing machine":["washing machine","washer"],
"television":["tv","television","smart tv","led tv","android tv"],
"air purifier":["air purifier"],
"coffeemaker":["coffee maker","coffee machine"],
"ac":["air conditioner","ac","split ac","window ac"],
"earphones":["earphones"],
"tv":["tv"],
"washing machine":["washing machine"],
"air cooler":["air cooler","cooler"],
"water purifier":["water purifier"],
"dish washer":["dish washer","dishwasher"],
"water heater":["water heater","heater"],
"iron box":["iron","iron box"],
"monitor":["monitor"],
"desktop":["desktop","pc"],
"moto":["moto","motorola"],
"headphones":["headphones","headphone"],
"earphones":["earphones","earphone"],
"induction stove":["induction","induction stove"],
"rice cooker":["rice cooker"],
"gaming console":["console","gaming console","gamingconsole","playstation"],
"fan":["fan","ceiling fan","table fan"],
"air purifier":["air purifier"],
"power bank":["powerbank","power bank"],
"copier":["copier","copier machine"],
}
# FEATURE WORDS
feature_words = [
"8gb","16gb","32gb","64gb","128gb","256gb","512gb","1tb",
"ram","ssd","hdd","camera","battery","gaming","display",
"amoled","oled","4g","5g","intel","i3","i5","i7","ryzen",
"touchscreen","wireless","bluetooth","noise cancellation",
"single door","double door","triple door","side by side","microwave oven","mixer grinder",
"ram","ssd","hdd","processor","intel","i3","i5","i7","ryzen",
"4g","5g","wifi","bluetooth","touchscreen",
"amoled","oled","lcd","hd","full hd","4k",
"battery","fast charging","camera","dual camera",
"noise cancellation","wireless",
"32 inch","40 inch","43 inch","50 inch","55 inch","65 inch",
"inverter","energy efficient","cooling","frost free",
"smart","android","led",
"slim","energy"
]
# FUNCTIONS
def extract_budget(query):
    query = query.lower()
    match = re.search(r'under\s*(\d+)', query)
    if match:
        return {"max_price": int(match.group(1))}
    match = re.search(r'below\s*(\d+)', query)
    if match:
        return {"max_price": int(match.group(1))}
    match = re.search(r'less than\s*(\d+)', query)
    if match:
        return {"max_price": int(match.group(1))}
    match = re.search(r'between\s*(\d+)\s*(and|-)\s*(\d+)', query)
    if match:
         return {
        "min_price": int(match.group(1)),
        "max_price": int(match.group(3))
    }       
    match = re.search(r'above\s*(\d+)', query)
    if match:
        return {"min_price": int(match.group(1))}
    return {}
import re
def detect_product_type(query):
    query = query.lower()
    best_match = None
    best_length = 0
    for product_type, keywords in product_type_keywords.items():
        for kw in keywords:
            pattern = rf'\b{re.escape(kw)}\b'   
            if re.search(pattern, query):
                if len(kw) > best_length:
                    best_match = product_type
                    best_length = len(kw)
    return best_match
def extract_features(query):
    query = query.lower()
    found = []
    door_match = re.findall(r'(single door|double door|triple door|side by side)', query)
    found.extend(door_match)
    kg_match = re.search(r'(\d+)\s*kg', query)
    if kg_match:
        found.append(kg_match.group(1) + " kg")
    inch_match = re.search(r'(\d+)\s*inch', query)
    if inch_match:
        found.append(inch_match.group(1) + " inch")
    for word in feature_words:
        if word in query:
            found.append(word)
    return list(set(found))
def extract_brand(query):
    query = query.lower()
    brands = df['brand'].str.lower().unique()
    for b in brands:
        if b in query:
            return b
    return None
def detect_exact_product(query):
    query = query.lower()
    important_words = [
        "iphone","macbook","galaxy","redmi",
        "oneplus","vivo","oppo","realme"
    ]
    for word in important_words:
        if word in query:
            return word
    return None
def extract_top_n(query):
    match = re.search(r'top\s*(\d+)', query)
    return int(match.group(1)) if match else None
def extract_rating(query):
    match = re.search(r'(\d+(\.\d+)?)\s*rating', query)
    return float(match.group(1)) if match else None
# STRICT FILTER (IMPORTANT)
def strict_filter_products(data, query):
    filtered_df = data.copy()
    query_lower = query.lower()
    synonyms = {
        "phone": "smartphone",
        "smartphone":"phone",
        "tv": "television",
        "ac": "air conditioner",
        "fridge": "refrigerator",
        "android": "android",
        "mixer grinder": "grinder",
        "moto": "motorola",
        "microwave": "oven",
    }
    for k, v in synonyms.items():
        query_lower = re.sub(rf'\b{k}\b', v, query_lower)
    # STEP 1
    exact_product = detect_exact_product(query_lower)
    if exact_product:
        filtered_df = filtered_df[
            filtered_df['combined_text'].str.contains(exact_product, case=False, na=False)
        ]
    # STEP 2
    detected_type = detect_product_type(query_lower)
    # STEP 3
    if detected_type is None:
        features = extract_features(query_lower)
        if features:
            temp_df = filtered_df.copy()

            for feat in features:
                temp_df = temp_df[
                    temp_df['combined_text'].str.contains(feat, case=False, na=False)
                ]
            filtered_df = temp_df
    if filtered_df.empty:
        return pd.DataFrame(columns=['product_name','brand','price','rating'])
    # STEP 4
    if detected_type is not None:
        keywords = product_type_keywords[detected_type]
        keywords = sorted(keywords, key=len, reverse=True)
        filtered_df = filtered_df[
            filtered_df['combined_text'].str.contains('|'.join(keywords), case=False, na=False)
        ]
        if detected_type == "smartphone":
            filtered_df = filtered_df[
                ~filtered_df['product_catalog'].str.contains("accessory", case=False, na=False)
            ]
    if filtered_df.empty:
        return pd.DataFrame(columns=['product_name','brand','price','rating','link'])
    # STEP 5
    brand = extract_brand(query_lower)
    if brand:
        filtered_df = filtered_df[
            filtered_df['brand'].str.lower() == brand
        ]
    if filtered_df.empty:
        return pd.DataFrame(columns=['product_name','brand','price','rating','link'])
    # STEP 6
    budget_info = extract_budget(query_lower)
    if "min_price" in budget_info:
        filtered_df = filtered_df[filtered_df['price'] >= budget_info["min_price"]]
    if "max_price" in budget_info:
        filtered_df = filtered_df[filtered_df['price'] <= budget_info["max_price"]]
    if filtered_df.empty:
        return pd.DataFrame(columns=['product_name','brand','price','rating','link'])
    # STEP 7
    features = extract_features(query_lower)
    for feat in features:
        temp_df = filtered_df[
            filtered_df['combined_text'].str.contains(feat, case=False, na=False)
        ]
        if not temp_df.empty:
            filtered_df = temp_df
    return filtered_df
# FINAL FUNCTION
def recommend_products(user_query):
    query_clean = clean_text(user_query)
    filtered_df = strict_filter_products(df, user_query)
    if filtered_df.empty:
        return "❌ Product not found"
    filtered_idx = filtered_df.index.tolist()
    filtered_tfidf = tfidf_matrix[filtered_idx]
    query_vec = tfidf.transform([query_clean])
#  TF-IDF
    tfidf_scores = cosine_similarity(query_vec, filtered_tfidf).flatten()
#  BERT
    query_bert = bert_model.encode([user_query])
    filtered_bert = bert_embeddings[filtered_idx]
    bert_scores = cosine_similarity(query_bert, filtered_bert).flatten()
#  FINAL
    scores = (0.6 * tfidf_scores) + (0.4 * bert_scores)
    top_n = extract_top_n(user_query.lower()) or 10
    top_idx = scores.argsort()[-top_n:][::-1]
    result_idx = [filtered_idx[i] for i in top_idx]
    result = df.loc[result_idx, ['product_name','brand','price','rating','link']].copy()
    rating_val = extract_rating(user_query.lower())
    if rating_val:
        result = result[result['rating'] >= rating_val]
    result = result.sort_values(by='rating', ascending=False)
    result = result.drop_duplicates().reset_index(drop=True)
    if result.empty:
        return "❌ Product not found"
    output = ""
    for _, row in result.iterrows():
        output += (
    f"<b>Product Name:</b> {row['product_name']}<br>"
    f"<b>Brand:</b> {row['brand']}<br>"
    f"<b>Price:</b> ₹{row['price']}<br>"
    f"<b>Rating:</b> ⭐ {row['rating']}<br>"
    f"<a href='{row['link']}' target='_blank'>🔗 View Product</a><br>"
    "<hr>"
)
    return output.strip()
if __name__ == "__main__":
    while True:
        query = input("Enter product: ")
        result = recommend_products(query)
        print("\n--- RESULT ---\n")
        print(result)
        print("\n====================\n")

        
        