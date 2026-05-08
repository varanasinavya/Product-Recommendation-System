from recommendation import recommend_products, detect_product_type
import re
# GLOBAL CONTEXT (MEMORY)
context = {
    "product": None,
    "budget": None
}
# HELP FUNCTIONS
def has_budget(text):
    return bool(re.search(
        r'under\s*\d+|below\s*\d+|less than\s*\d+|between\s*\d+\s*and\s*\d+|above\s*\d+',
        text
    ))
def has_brand(text):
    brands = ["samsung","apple","redmi","oneplus","realme","motorola","vivo","oppo"]
    return any(b in text for b in brands)
def detect_intent(text):
    text = text.lower()
    if any(word in text for word in ["hi", "hello", "hey"]):
        return "greeting"
    if "thank" in text:
        return "thanks"
    if "bye" in text:
        return "bye"
    if "suggest" in text or "recommend" in text:
        return "help"
    if "i want" in text or "looking for" in text or "need" in text:
        return "need"
    if any(word in text for word in ["under", "below", "between", "above"]):
        return "budget"
    return "recommendation"
# MAIN CHAT HANDLER
def chat_handler(user_input):
    global context
    text = user_input.lower()
    def has_product(text):
        return detect_product_type(text) is not None
    #  1. DIRECT QUERY → PRIORITY
    if has_product(text) and has_budget(text):
        return recommend_products(user_input)
    #  2. ONLY PRODUCT → ALSO RECOMMEND
    if has_product(text):
        return recommend_products(user_input)
    #  3. CONTEXT (optional)
    if has_product(text):
        context["product"] = text
    if has_budget(text):
        context["budget"] = text
    if context["product"] and context["budget"]:
        final_query = context["product"] + " " + context["budget"]
        context = {"product": None, "budget": None}
        return recommend_products(final_query)
    #  4. THEN INTENT
    intent = detect_intent(text)
    if intent == "greeting":
        return "Hi 👋 What product are you looking for?"
    elif intent == "help":
        return "Sure 👍 Tell me product type and budget"
    else:
        return recommend_products(user_input)
    
    