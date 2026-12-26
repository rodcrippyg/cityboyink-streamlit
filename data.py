# City Boy Ink — site content as data.
# Every string below is taken verbatim from the approved showing copy
# (~/workspace/cityboyink-preview/, Look 1, approved by Rod Dec 25, 2026).
# The layout in app.py renders from this file only — edit content here.

BUSINESS = {
    "name": "City Boy Ink",
    "phone_display": "(585) 471-8939",
    "phone_href": "tel:+15854718939",
    "email": "cityboyink585@gmail.com",
    "address_lines": ["234 Andrews St, Suite C", "Rochester, NY 14604"],
    "address_one_line": "234 Andrews St, Suite C, Rochester, NY 14604",
    "directions_url": "https://www.google.com/maps/search/?api=1&query=234%20Andrews%20St%20Suite%20C%2C%20Rochester%2C%20NY%2014604",
    "logo": "logo.png",
}

SOCIALS = [
    {"label": "Facebook", "href": "https://www.facebook.com/profile.php?id=100075525415356"},
    {"label": "Instagram", "href": "https://www.instagram.com/cityboyink585/"},
    {"label": "Twitter", "href": "https://twitter.com/CityBoy_Ink585"},
]

HOURS = [
    {"days": "Monday – Friday", "time": "12:00 PM – 8:00 PM"},
    {"days": "Saturday", "time": "11:00 AM – 6:00 PM"},
    {"days": "Sunday", "time": "Closed"},
]

NAV = [
    {"label": "The Work", "href": "#work"},
    {"label": "The Artist", "href": "#artist"},
    {"label": "Services", "href": "#services"},
    {"label": "Visit", "href": "#visit"},
]

MARQUEE_ITEMS = [
    "Traditional",
    "Black & Grey",
    "Fine Line",
    "Custom",
    "Piercing",
    "(585) 471-8939",
    "234 Andrews St, Suite C, Rochester, NY 14604",
]

HERO = {
    "video": "hero.mp4",
    "poster": "hero-poster.jpg",
    "video_label": "City Boy Ink shop video — the shop front door and the Rochester skyline at dusk",
    "badge": "Free consultations",
    "frames": ["hero-frame-1.jpg", "hero-frame-2.jpg", "hero-frame-3.jpg", "hero-frame-4.jpg", "hero-frame-5.jpg"],
}

INTRO = {
    "text": "Let us make your unique tattoo. From traditional tattooing to medical and cosmetic, Luke will help bring your unique tattoo to life — downtown Rochester.",
    "book_cta": "Book a free consultation",
    "call_cta": "Call (585) 471-8939",
}

# The Work — 17 pieces, in the approved site's order.
WORK = [
    {"kind": "image", "src": "work-heart.jpg", "alt": "Red anatomical heart tattoo on a forearm", "title": "Anatomical Heart", "tag": "Color Work", "service": "Custom tattooing"},
    {"kind": "image", "src": "work-portrait.jpg", "alt": "Black and grey portrait tattoo on an arm", "title": "Portrait", "tag": "Black & Grey", "service": "Custom tattooing"},
    {"kind": "video", "src": "clip-in-the-chair.mp4", "poster": "clip-in-the-chair-poster.jpg", "alt": "Video clip of a bird tattoo being worked on at City Boy Ink", "title": "In the Chair", "tag": "Studio Video · 0:48"},
    {"kind": "image", "src": "work-matching.jpg", "alt": "Matching black and grey portrait tattoos on two arms", "title": "Matching Portraits", "tag": "Black & Grey", "service": "Custom tattooing"},
    {"kind": "image", "src": "work-fish.jpg", "alt": "Fish tattoo on an arm", "title": "Fish", "tag": "Black & Grey", "service": "Custom tattooing"},
    {"kind": "image", "src": "work-turtle.jpg", "alt": "Sea turtle tattoo with detailed shell shading", "title": "Sea Turtle", "tag": "Black & Grey", "service": "Custom tattooing"},
    {"kind": "image", "src": "work-landscape.jpg", "alt": "Forest and lake landscape tattoo", "title": "Forest & Lake", "tag": "Black & Grey", "service": "Custom tattooing"},
    {"kind": "image", "src": "work-woman-portrait.jpg", "alt": "Woman's portrait tattoo shown from two angles", "title": "Woman's Portrait", "tag": "Color Work", "service": "Custom tattooing"},
    {"kind": "video", "src": "clip-fresh-ink.mp4", "poster": "clip-fresh-ink-poster.jpg", "alt": "Video clip of tattoo work in the City Boy Ink studio", "title": "Fresh Ink", "tag": "Studio Video · 0:17"},
    {"kind": "image", "src": "work-dog.jpg", "alt": "Dog photograph beside its matching dog portrait tattoo", "title": "Dog & Its Portrait", "tag": "Black & Grey", "service": "Custom tattooing"},
    {"kind": "image", "src": "work-tiger-eyes.jpg", "alt": "Tiger eyes tattoo on an arm", "title": "Tiger Eyes", "tag": "Color Work", "service": "Custom tattooing"},
    {"kind": "image", "src": "work-eye-rose.jpg", "alt": "Eye and rose tattoo in red and green", "title": "Eye & Rose", "tag": "Traditional", "service": "Traditional tattooing"},
    {"kind": "image", "src": "work-red-rose.jpg", "alt": "Red rose tattoo on an arm", "title": "Red Rose", "tag": "Color Work", "service": "Custom tattooing"},
    {"kind": "image", "src": "work-grey-rose.png", "alt": "Black and grey rose tattoo on an arm", "title": "Grey Rose", "tag": "Black & Grey", "service": "Custom tattooing"},
    {"kind": "image", "src": "work-liberty.png", "alt": "Statue of Liberty portrait tattoo", "title": "Liberty Portrait", "tag": "Black & Grey", "service": "Custom tattooing"},
    {"kind": "image", "src": "work-brows-before-after.jpg", "alt": "Before and after cosmetic eyebrow tattooing", "title": "Brows — Before & After", "tag": "Cosmetic", "service": "Cosmetic tattooing"},
    {"kind": "image", "src": "work-brow-example.jpg", "alt": "Cosmetic eyebrow tattooing example", "title": "Brow Detail", "tag": "Cosmetic", "service": "Cosmetic tattooing"},
]

WORK_SECTION = {
    "eyebrow": "Off the studio wall",
    "heading": "The Work",
    "intro": "Detailed & high-quality tattoos — Luke’s real pieces and studio clips, straight from the shop. Swipe through, then make one yours at the consultation.",
}

ARTIST = {
    "eyebrow": "The artist",
    "heading": "Meet Luke",
    "photo": "luke-red.png",
    "photo_alt": "Luke tattooing at his workstation under red studio light",
    "caption": "Luke — City Boy Ink",
    "quote": "“I am Luke, and I am the artist behind City Boy Ink.”",
    "bio": "As an artist with over 10 years tattoo experience, it’s my passion to create tattoos that are unique and beautiful. Whether you know exactly what you want, or if you want a free consultation to help you figure it out, I’m ready to help make your unique tattoo come to life.",
    "favorites_label": "Favorite styles:",
    "favorites": "Traditional · Black & Grey Realism",
    "cta": "Talk to Luke — free consultation",
    "strip_note": "Inside the studio — Andrews Street, Rochester",
}

STUDIO_STRIP = [
    {"src": "studio-artist.png", "alt": "Close-up of Luke tattooing a client's arm", "caption": "Luke at work"},
    {"src": "studio-supplies.jpg", "alt": "Tattoo supplies with the teal City Boy Ink sign", "caption": "The setup"},
    {"src": "studio-station.jpg", "alt": "Tattoo workstation with blue and purple lighting", "caption": "The station"},
    {"src": "studio-ink.png", "alt": "Close-up of a tattoo artist applying ink at the workstation", "caption": "Ink going in"},
    {"src": "studio-progress.png", "alt": "Close-up of tattoo work in progress at City Boy Ink", "caption": "Work in progress"},
    {"src": "studio-hands.png", "alt": "Close-up of a tattoo artist applying ink", "caption": "Steady hands"},
]

SERVICES_SECTION = {
    "eyebrow": "Services — pick your piece",
    "heading": "Wear something you’ll love for life",
    "intro": "Five ways in, one standard: work you’re proud to show off. Every tattoo starts with a free consultation — bring a finished idea or a rough one, and leave with a plan.",
    "why": ["Free consultations", "10+ years of tattoo experience", "Downtown Rochester — 234 Andrews St"],
}

# Five services — NO PRICES anywhere (Rod's rule).
SERVICES = [
    {
        "name": "Custom Tattooing", "service": "Custom tattooing", "tag": "One of One",
        "hook": "If you can picture it, Luke can draw it — for your body only.",
        "detail": "Start with an idea, a photo, a story, or just a feeling. Luke draws original work around your placement and your story — a piece nobody else walks around wearing.",
        "points": ["Original drawing — made for you, not pulled off a wall", "Built around your placement, size, and story", "Sketch it out together at a free consultation"],
        "cta": "Design my custom piece", "image": "studio-artist.png", "alt": "Luke tattooing a client's arm at City Boy Ink",
    },
    {
        "name": "Traditional Tattooing", "service": "Traditional tattooing", "tag": "Bold & Timeless",
        "hook": "Bold lines and packed color that still read clear years from now.",
        "detail": "The classics endure for a reason — and Traditional is one of Luke's favorite styles. Bring a design you love, or start a brand-new one, and watch it come to life clean and solid.",
        "points": ["One of Luke's favorite styles, 10+ years in", "Bring a design — or start one from scratch", "Clean, confident work made to hold up"],
        "cta": "Start my traditional piece", "image": "work-liberty.png", "alt": "Statue of Liberty portrait tattoo by City Boy Ink",
    },
    {
        "name": "Cosmetic Tattooing", "service": "Cosmetic tattooing", "tag": "Wake Up Ready",
        "hook": "Brows that frame your face every morning — no mirror time required.",
        "detail": "Brow work planned around your features, plus restorative options including areola restoration. See the real before-and-after in The Work.",
        "points": ["Brow work — see the real before & after on this page", "Restorative options, including areola restoration", "Planned around your features, start to finish"],
        "cta": "Talk through my options", "image": "service-cosmetic.jpg", "alt": "Cosmetic eyebrow tattoo detail",
    },
    {
        "name": "Medical Tattooing", "service": "Medical tattooing", "tag": "Private & Restorative",
        "hook": "Careful, private work that helps you feel like yourself again.",
        "detail": "For things like scarring — handled with care and complete privacy, starting with a free, private consultation at your pace. No pressure, no audience.",
        "points": ["Discussed privately at your consultation", "Handled with care, at your pace", "For scarring and restorative needs"],
        "cta": "Book a private consultation", "image": "work-brows-before-after.jpg", "alt": "Before and after cosmetic eyebrow tattooing",
    },
    {
        "name": "Piercing", "service": "Piercing", "tag": "Clean & Calm",
        "hook": "The piercing you want, done right the first time.",
        "detail": "No rushed counter, no chaos — a clean, calm studio and a professional hand. Tell us the placement when you book, and ask about jewelry.",
        "points": ["Clean, calm studio setting", "Ask about placement and jewelry at booking", "Book your piercing in a couple of taps"],
        "cta": "Book my piercing", "image": "service-piercing.jpg", "alt": "Tattoo equipment and ink bottles at a City Boy Ink workstation",
    },
]

TESTIMONIALS_SECTION = {
    "eyebrow": "Testimonials",
    "heading": "What our customers are saying",
    "intro": "In their own words — real reviews from the shop's clients.",
}

# Six testimonials — verbatim from the approved showing copy.
TESTIMONIALS = [
    {"name": "S. Sutton", "text": "Luke is an amazing artist. Listens to what you want and makes it come to life and even better than you thought it could be. Very respectful, friendly and down to earth person. I recommend him to everyone I talk to and get compliments on my tattoos constantly!", "image": "work-dog.jpg", "alt": "Dog photograph beside its matching dog portrait tattoo"},
    {"name": "I. Adams", "text": "So much I can say about Luke, he’s an amazing artist when it comes to tattooing. He’s very light handed which is important (less pain). He always remains very professional during your sessions. He’s very easy to talk to and plans out every tattoo with your vision in mind. He’s a total mastermind when it comes to his work. Make sure you book with him. You won’t be disappointed.", "image": "work-tiger-eyes.jpg", "alt": "Tiger eyes tattoo on an arm"},
    {"name": "A. Leckinger", "text": "Luke consistently provides the most amazing work. The shop is always clean and nice. His professionalism and attention to detail are unmatched. Each piece he’s ever done for me comes out more amazing than I had ever imagined. He is very patient with making sure you get exactly what you want, and provides you with aftercare instructions to make sure your tattoo heals and stays looking amazing.", "image": "work-portrait.jpg", "alt": "Black and grey portrait tattoo on an arm"},
    {"name": "A. Tuttle", "text": "Luke is an amazing artist and I couldn’t imagine going anywhere else for my tattoos. He’s very patient if you need to take a break, and he takes his time to make sure that your tattoo is perfect. It was a great experience overall.", "image": "work-landscape.jpg", "alt": "Forest and lake landscape tattoo"},
    {"name": "M. Leckinger", "text": "Luke did my first large tattoo, and did an amazing job. The ink came out great, everything was very clean, and he is a really easy guy to talk to. I will definitely be coming back for my next piece.", "image": "work-brow-example.jpg", "alt": "Cosmetic eyebrow tattooing example"},
    {"name": "N. Dimon", "text": "Hands down the best and the most professional tattoo artist I have ever been to. He achieved exactly what I wanted and more with a special tattoo in memory of my mother. I couldn't imagine it done any better. He is a very down to earth and level headed person. I'll now never go to another artist because I am so wowed by his work.", "image": "work-red-rose.jpg", "alt": "Red rose tattoo on an arm"},
]

VISIT = {
    "eyebrow": "Visit",
    "heading": "Downtown Rochester",
    "intro": "Walk-ins start with a conversation. Hours are below — call ahead on holidays.",
    "map_image": "map.png",
    "map_alt": "Map of downtown Rochester with a pin on City Boy Ink at 234 Andrews Street",
    "map_note": "Tap the map for directions to the shop.",
    "book_cta": "Book consultation",
    "call_cta": "Call the shop",
    "directions_cta": "Get directions",
}

FOOTER = {
    "blurb": "Tattoo & piercing in downtown Rochester — custom, traditional, medical, and cosmetic tattooing by Luke.",
    "explore_heading": "Explore",
    "find_heading": "Find us",
    "copyright": "© {year} City Boy Ink — Rochester, NY",
}

BOOKING = {
    "title": "Request your spot",
    "form_code": "Form CB-01",
    "request_types": ["Free consultation", "Tattoo appointment", "Piercing"],
    "services": ["Custom tattooing", "Traditional tattooing", "Medical tattooing", "Cosmetic tattooing", "Piercing"],
    "submit": "Send booking request",
    "note": "The shop calls you back to confirm. Prefer to talk? Call (585) 471-8939.",
    "confirm_eyebrow": "Request received",
    "confirm_heading": "You are on the list, {first_name}",
    "confirm_note": "The shop reviews your idea and calls {phone} to confirm a time around {date}. Need to change anything before then? Call (585) 471-8939 and reference your request.",
    "another": "Send another request",
    "done": "Done",
}

# The approved site's five visitor themes (Theme 1 = the business's own colors).
THEMES = {
    "1": {"--bg": "#fbfbfd", "--surface": "#ffffff", "--text": "#14161c", "--dim": "#5d6470", "--border": "#dfe3ec", "--accent": "#ec008c", "--accent-2": "#0094ff", "--on-accent": "#ffffff", "--ink": "#0d1526", "--ink-2": "#16213a", "--ink-text": "#f4f7ff", "--ink-dim": "#9fb0cc"},
    "2": {"--bg": "#f4f1ec", "--surface": "#fffdf8", "--text": "#171614", "--dim": "#6f6a5e", "--border": "#d8d2c4", "--accent": "#c8102e", "--accent-2": "#c8102e", "--on-accent": "#ffffff", "--ink": "#111110", "--ink-2": "#232220", "--ink-text": "#f4f1ec", "--ink-dim": "#a49d8f"},
    "3": {"--bg": "#08131a", "--surface": "#0e1f29", "--text": "#e8f4f6", "--dim": "#8fb3bd", "--border": "#1e3a44", "--accent": "#19c2b8", "--accent-2": "#19c2b8", "--on-accent": "#03211e", "--ink": "#04090d", "--ink-2": "#0a161d", "--ink-text": "#e8f4f6", "--ink-dim": "#7d9aa5"},
    "4": {"--bg": "#f6efe3", "--surface": "#fffaf0", "--text": "#221c12", "--dim": "#7a6c52", "--border": "#ddd0b8", "--accent": "#a8740a", "--accent-2": "#a8740a", "--on-accent": "#ffffff", "--ink": "#171208", "--ink-2": "#241b0d", "--ink-text": "#f6efe3", "--ink-dim": "#b3a582"},
    "5": {"--bg": "#12081f", "--surface": "#1c0f31", "--text": "#f1eafd", "--dim": "#a68fd0", "--border": "#35205a", "--accent": "#9b51e0", "--accent-2": "#9b51e0", "--on-accent": "#ffffff", "--ink": "#0a0514", "--ink-2": "#150a26", "--ink-text": "#f1eafd", "--ink-dim": "#8f76b8"},
}
