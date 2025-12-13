import requests
from bs4 import BeautifulSoup as soup
import tkinter as tk
from tkinter import scrolledtext
import webbrowser
from PIL import Image, ImageTk

class NewsChatbot:
    def __init__(self):
        # Google News RSS base URL
        self.base_url = "https://news.google.com/rss"

    def get_news(self, category=None, query=None):
        """Fetches news articles based on the category or search query."""
        if category:
            # Fetch news for a specific category from Google News
            url = f"{self.base_url}/headlines/section/topic/{category.upper()}"
        elif query:

            url = f"{self.base_url}/search?q={query}"
        else:
            # Default URL for top headlines
            url = f"{self.base_url}/topstories"

        response = requests.get(url)

        if response.status_code == 200:
            # Parse the RSS feed using BeautifulSoup
            sp_page = soup(response.content, 'xml')
            news_items = sp_page.find_all('item')
            if news_items:
                return news_items
            else:
                return "Sorry, no articles found for this query."
        else:
            return "Sorry, there was an error fetching the news."

    def format_news(self, articles):
        """Formats the news articles for easy reading."""
        formatted_news = ""
        for i, article in enumerate(articles):
            title = article.title.text
            description = article.description.text if article.description else 'No description available'
            url = article.link.text
            formatted_news += f"{i + 1}. {title}\nDescription: {description}\nLink: {url}\n\n"
        return formatted_news
class NewsApp:    #(3)
    def __init__(self, root):
        self.root = root
        self.root.title("News Chatbot")
        self.root.geometry("1366x768")

        # Create a Canvas widget to set the background  (4)
        self.canvas = tk.Canvas(self.root, width=600, height=600)
        self.canvas.pack(fill="both", expand=True)

        # Set background image on the Canvas  (5)
        self.bg_image = Image.open("bg.jpg")
        self.bg_image = self.bg_image.resize((1550, 850), Image.Resampling.LANCZOS)
        self.bg_image = ImageTk.PhotoImage(self.bg_image)
        self.canvas.create_image(0, 0, image=self.bg_image, anchor="nw")

        # Create an instance of NewsChatbot   (6)
        self.chatbot = NewsChatbot()

        # Create a text widget for the conversation output  (7)
        self.text_area = scrolledtext.ScrolledText(self.root, wrap=tk.WORD, width=187, height=30, state=tk.DISABLED)
        self.text_area.place(x=10, y=10)
        self.text_area.configure(bg="white")

        self.label = tk.Label(self.root,text="Enter the News Topic:", width=20)
        self.label.place(x=400, y=580)
        # Create an entry widget for user input
        self.entry = tk.Entry(self.root, width=150)
        self.entry.place(x=20, y=620)


        self.send_button = tk.Button(self.root, text="Send", width=20, command=self.process_input)
        self.send_button.place(x=1200, y=550)  # Position the button


        self.quit_button = tk.Button(self.root, text="Quit", width=20, command=self.quit_app)  #call quit_app function
        self.quit_button.place(x=1200, y=610)  # Position the quit button

    def process_input(self):
        user_input = self.entry.get()
        if user_input:
            self.update_chat(f"You: {user_input}\n")

            # Check if user is asking for specific categories
            if 'sports' in user_input.lower():
                self.update_chat("Fetching the latest sports news...\n")
                articles = self.chatbot.get_news(category='sports')
            elif 'technology' in user_input.lower():
                self.update_chat("Fetching the latest technology news...\n")
                articles = self.chatbot.get_news(category='technology')
            elif 'business' in user_input.lower():
                self.update_chat("Fetching the latest business news...\n")
                articles = self.chatbot.get_news(category='business')
            elif 'health' in user_input.lower():
                self.update_chat("Fetching the latest health news...\n")
                articles = self.chatbot.get_news(category='health')
            elif 'science' in user_input.lower():
                self.update_chat("Fetching the latest science news...\n")
                articles = self.chatbot.get_news(category='science')
            else:
                self.update_chat("Searching for news based on your query...\n")
                articles = self.chatbot.get_news(query=user_input)

            # Display the news if articles are found  (13)
            if isinstance(articles, list) and len(articles) > 0:
                formatted_news = self.chatbot.format_news(articles)
                self.update_chat(f"\nHere are the latest news articles:\n{formatted_news}")
            else:
                self.update_chat("Sorry, I couldn't find any news for that topic.\n")

            # Clear the entry box  (14)
            self.entry.delete(0, tk.END)

    def update_chat(self, message):   #(10)
        self.text_area.configure(state=tk.NORMAL)
        self.text_area.insert(tk.END, message)
        self.text_area.configure(state=tk.DISABLED)
        self.text_area.yview(tk.END)

        # Make URLs clickable  (11)
        self.make_urls_clickable()

    def make_urls_clickable(self):
        # Find all URLs in the text area and bind them to open in a browser
        self.text_area.tag_configure("url", foreground="green", underline=True)
        start_pos = '1.0'
        while True:
            # Search for a URL pattern (simple URL regex)
            url_start = self.text_area.search("http", start_pos, stopindex=tk.END)
            if not url_start:
                break
            url_end = self.text_area.search(" ", url_start, stopindex=tk.END)
            if not url_end:
                url_end = tk.END


            self.text_area.tag_add("url", url_start, url_end)
            self.text_area.tag_bind("url", "<Button-1>", self.create_url_callback(url_start, url_end))
            start_pos = url_end

    def create_url_callback(self, url_start, url_end):
        """Returns a callback function that opens the URL when clicked."""
        def callback(event):
            url = self.text_area.get(url_start, url_end)
            webbrowser.open(url)
        return callback

    def quit_app(self):self.root.quit()



if __name__ == "__main__":
    root = tk.Tk()
    app = NewsApp(root)
    root.mainloop()
