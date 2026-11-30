import os
import django

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
django.setup()

from library.models import Book, Member

book_seeds = [
    ("Introduction to Python Programming", "John Smith", "Programming"),
    ("Django Web Development", "Sarah Johnson", "Programming"),
    ("Data Structures and Algorithms", "Robert Brown", "Computer Science"),
    ("Database Systems", "Linda Davis", "Database"),
    ("Artificial Intelligence Basics", "Michael Wilson", "AI"),
    ("Machine Learning with Python", "Emily Taylor", "AI"),
    ("Computer Networks", "David Anderson", "Networking"),
    ("Operating Systems", "Jennifer Thomas", "Computer Science"),
    ("Software Engineering Principles", "Daniel Jackson", "Software Engineering"),
    ("Web Design Fundamentals", "Jessica White", "Web Development"),
    ("Java Programming Guide", "James Harris", "Programming"),
    ("C Programming Essentials", "Patricia Martin", "Programming"),
    ("C++ in Practice", "Christopher Thompson", "Programming"),
    ("JavaScript for Beginners", "Nancy Garcia", "Web Development"),
    ("HTML and CSS Handbook", "Mark Martinez", "Web Development"),
    ("React Development", "Barbara Robinson", "Web Development"),
    ("Node.js Applications", "William Clark", "Web Development"),
    ("REST API Design", "Elizabeth Rodriguez", "Web Development"),
    ("Cloud Computing Essentials", "Richard Lewis", "Cloud Computing"),
    ("Cybersecurity Fundamentals", "Susan Lee", "Security"),
    ("Ethical Hacking Basics", "Joseph Walker", "Security"),
    ("Computer Organization", "Margaret Hall", "Computer Science"),
    ("Discrete Mathematics", "Thomas Allen", "Mathematics"),
    ("Linear Algebra for Computing", "Sandra Young", "Mathematics"),
    ("Probability and Statistics", "Charles Hernandez", "Mathematics"),
    ("Calculus for Engineers", "Ashley King", "Mathematics"),
    ("Digital Logic Design", "Daniel Wright", "Electronics"),
    ("Embedded Systems", "Karen Lopez", "Electronics"),
    ("Internet of Things", "Matthew Hill", "Technology"),
    ("Mobile App Development", "Dorothy Scott", "Mobile Development"),
    ("Android Programming", "Anthony Green", "Mobile Development"),
    ("iOS App Design", "Donna Adams", "Mobile Development"),
    ("UX Design Essentials", "Paul Baker", "Design"),
    ("Human Computer Interaction", "Ruth Nelson", "Design"),
    ("Information Systems Management", "Steven Carter", "Information Systems"),
    ("Data Mining Concepts", "Michelle Mitchell", "Data Science"),
    ("Big Data Analytics", "Kevin Perez", "Data Science"),
    ("Data Visualization", "Laura Roberts", "Data Science"),
    ("Deep Learning Fundamentals", "Brian Turner", "AI"),
    ("Natural Language Processing", "Amy Phillips", "AI"),
    ("Computer Vision", "George Campbell", "AI"),
    ("Robotics Engineering", "Rebecca Parker", "Robotics"),
    ("Blockchain Technology", "Edward Evans", "Technology"),
    ("Digital Marketing", "Sharon Edwards", "Business"),
    ("Project Management", "Ronald Collins", "Business"),
    ("Principles of Economics", "Cynthia Stewart", "Economics"),
    ("Business Communication", "Anthony Sanchez", "Business"),
    ("Financial Accounting", "Kathleen Morris", "Finance"),
    ("Entrepreneurship Today", "Jason Rogers", "Business"),
    ("Leadership and Management", "Shirley Reed", "Business"),
    ("Research Methods", "Justin Cook", "Research"),
    ("Technical Writing", "Megan Morgan", "Writing"),
    ("English Grammar Guide", "Ralph Bell", "Language"),
    ("Public Speaking", "Andrea Murphy", "Communication"),
    ("World History Overview", "Samuel Bailey", "History"),
    ("Modern Indian History", "Marilyn Rivera", "History"),
    ("Introduction to Philosophy", "Philip Cooper", "Philosophy"),
    ("Psychology Essentials", "Deborah Richardson", "Psychology"),
    ("Sociology Today", "Raymond Cox", "Sociology"),
    ("Environmental Science", "Carol Howard", "Environment"),
    ("Climate Change Explained", "Dennis Ward", "Environment"),
    ("Renewable Energy Systems", "Janet Torres", "Energy"),
    ("Physics for Computing", "Jerry Peterson", "Physics"),
    ("Chemistry Fundamentals", "Diane Gray", "Science"),
    ("Biology Essentials", "Arthur Ramirez", "Science"),
    ("Human Anatomy Basics", "Julie James", "Health Science"),
    ("Public Health Introduction", "Henry Watson", "Health Science"),
    ("Nutrition and Wellness", "Alice Brooks", "Health Science"),
    ("Creative Writing Workshop", "Douglas Kelly", "Literature"),
    ("Short Stories Collection", "Jean Sanders", "Literature"),
    ("Poetry Across Cultures", "Walter Price", "Literature"),
    ("Introduction to World Literature", "Marjorie Bennett", "Literature"),
    ("Indian English Literature", "Peter Wood", "Literature"),
    ("Shakespeare: Selected Plays", "Diana Barnes", "Literature"),
    ("Contemporary Fiction", "Harold Ross", "Literature"),
    ("Mystery Writing", "Joyce Henderson", "Literature"),
    ("Introduction to Sociology Research", "Carl Coleman", "Sociology"),
    ("Ethics in Technology", "Evelyn Jenkins", "Ethics"),
    ("Privacy and Data Protection", "Randy Perry", "Security"),
    ("Linux Administration", "Frances Powell", "Operating Systems"),
    ("Git and Version Control", "Louis Long", "Software Engineering"),
    ("DevOps Practices", "Phyllis Patterson", "Software Engineering"),
    ("Software Testing Handbook", "Albert Hughes", "Software Engineering"),
    ("Agile Development", "Kathryn Flores", "Software Engineering"),
    ("Computer Graphics", "Jesse Washington", "Computer Science"),
    ("Game Development Basics", "Gloria Butler", "Game Development"),
    ("SQL Query Cookbook", "Bruce Simmons", "Database"),
    ("Data Modeling", "Teresa Foster", "Database"),
    ("PostgreSQL in Practice", "Wayne Gonzales", "Database"),
    ("NoSQL Database Design", "Sara Bryant", "Database"),
    ("Information Retrieval", "Eugene Alexander", "Information Systems"),
    ("Search Engine Technology", "Martha Russell", "Technology"),
    ("Algorithms in Python", "Roy Griffin", "Programming"),
    ("Competitive Programming", "Lillian Diaz", "Programming"),
    ("Functional Programming", "Bobby Hayes", "Programming"),
    ("Design Patterns", "Marilyn Myers", "Software Engineering"),
    ("Clean Code Practices", "Sean Ford", "Software Engineering"),
    ("Microservices Architecture", "Rose Hamilton", "Software Engineering"),
    ("Computer Science Career Guide", "Howard Graham", "Career"),
    ("Digital Libraries", "Irene Sullivan", "Library Science"),
    ("Library Management Systems", "Fred Wallace", "Library Science"),
]

members_data = [
    ("LAMS1001", "Aarav Sharma", "aarav.sharma@example.com", "student"),
    ("LAMS1002", "Ananya Iyer", "ananya.iyer@example.com", "student"),
    ("LAMS1003", "Rohan Mehta", "rohan.mehta@example.com", "student"),
    ("LAMS1004", "Diya Nair", "diya.nair@example.com", "student"),
    ("LAMS1005", "Arjun Reddy", "arjun.reddy@example.com", "student"),
    ("LAMS1006", "Meera Krishnan", "meera.krishnan@example.com", "faculty"),
    ("LAMS1007", "Kiran Patel", "kiran.patel@example.com", "faculty"),
    ("LAMS1008", "Priya Menon", "priya.menon@example.com", "staff"),
    ("LAMS1009", "Vikram Rao", "vikram.rao@example.com", "student"),
    ("LAMS1010", "Ishita Das", "ishita.das@example.com", "student"),
]

books_added = 0
books_skipped = 0

for index, (title, author, category) in enumerate(book_seeds, start=1):
    isbn = f"978000000{index:04d}"
    book, created = Book.objects.get_or_create(
        isbn=isbn,
        defaults={
            "title": title,
            "author": author,
            "publisher": "LAMS Sample Press",
            "category": category,
            "total_copies": (index % 5) + 1,
        },
    )
    if created:
        books_added += 1
    else:
        books_skipped += 1

members_added = 0
members_skipped = 0

for member_id, name, email, member_type in members_data:
    member, created = Member.objects.get_or_create(
        member_id=member_id,
        defaults={
            "name": name,
            "email": email,
            "member_type": member_type,
        },
    )
    if created:
        members_added += 1
    else:
        members_skipped += 1

print("\nLAMS sample data import complete.")
print(f"Book records in this dataset: {len(book_seeds)}")
print(f"New books added: {books_added}; existing matching ISBNs skipped: {books_skipped}")
print(f"New members added: {members_added}; existing matching member IDs skipped: {members_skipped}")
print(f"Total books currently in database: {Book.objects.count()}")
print(f"Total members currently in database: {Member.objects.count()}")
print("Existing records and loans were not deleted or modified.")
