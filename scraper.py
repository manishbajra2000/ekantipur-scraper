from playwright.sync_api import sync_playwright
import json


with sync_playwright() as p:
    # Launch Chromium browser
    browser = p.chromium.launch(headless=False)

    # Open a new browser page
    context = browser.new_context()
    page = context.new_page()

    # Open eKantipur homepage
    page.goto("https://ekantipur.com")

    # Wait for homepage to fully load
    page.wait_for_load_state("domcontentloaded")

    print("Homepage opened successfully!")

    # Try closing advertisement popup if it appears
    try:
        skip_button = page.query_selector('button.inter')

        if skip_button:
            skip_button.click()
            print("Advertisement popup closed")

    except Exception as e:
        print("No popup found")

    # Open entertainment section
    page.click('a[href="https://ekantipur.com/entertainment"]')

    # Wait for entertainment page to load
    page.wait_for_load_state("domcontentloaded")

    print("Entertainment page opened successfully!")

    # Find article cards
    cards = page.query_selector_all("div.category")

    print(f"Found {len(cards)} article cards")

    # Store extracted article data
    articles = []

    # Extract top 5 articles
    for card in cards[:5]:

        try:
            # Extract title
            title_element = card.query_selector("h2 a")
            title = title_element.text_content().strip() if title_element else None

            # Extract image URL
            image_element = card.query_selector("div.category-image img")

            image_url = None

            if image_element:
                image_url = image_element.get_attribute("src")

                # Handle lazy-loaded images
                if not image_url:
                    image_url = image_element.get_attribute("data-src")

            # Extract author
            author_element = card.query_selector("div.author-name a")

            author = None

            if author_element:
                author = author_element.text_content().strip()

            # Category is Entertainment section
            category = "मनोरञ्जन"

            # Create article dictionary
            article_data = {
                "title": title,
                "image_url": image_url,
                "category": category,
                "author": author
            }

            # Add to articles list
            articles.append(article_data)

        except Exception as e:
            print(f"Error extracting article: {e}")

    # Go back to homepage
    page.goto("https://ekantipur.com")

    page.wait_for_load_state("domcontentloaded")

    # Handle popup again if it appears
    try:
        skip_button = page.query_selector('button.inter')

        if skip_button:
            skip_button.click()

    except:
        pass

    # Cartoon data dictionary
    cartoon_data = {}

    try:
        # Select active cartoon slide
        cartoon_slide = page.query_selector(
            "div.swiper-slide.c-slide.swiper-slide-active"
        )

        if cartoon_slide:

            # Select cartoon image
            cartoon_image = cartoon_slide.query_selector("img")

            cartoon_title = None
            cartoon_image_url = None

            if cartoon_image:

                # Extract title from alt attribute
                cartoon_title = cartoon_image.get_attribute("alt")

                # Extract actual image src
                cartoon_image_url = cartoon_image.get_attribute("src")

                # Fallback for lazy loading
                if not cartoon_image_url:
                    cartoon_image_url = cartoon_image.get_attribute("data-src")

            cartoon_data = {
                "title": cartoon_title,
                "image_url": cartoon_image_url,
                "author": None
            }

    except Exception as e:
        print(f"Error extracting cartoon: {e}")

    # Save extracted articles to JSON file
    with open("output.json", "w", encoding="utf-8") as file:
        final_data = {
            "entertainment_articles": articles,
            "cartoon_of_the_day": cartoon_data
        }

        json.dump(final_data, file, ensure_ascii=False, indent=2)

    print("Data saved to output.json")

    input("Press Enter to close browser...")

    context.close()
    browser.close()