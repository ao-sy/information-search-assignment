import pandas as pd
import random
from datetime import datetime, timedelta

class DataLoader:
    def __init__(self):
        self.documents = None
        self.user_logs = None
        self.users = ['User A', 'User B', 'User C']

    def generate_data(self):
        """Generates mock data for documents and user logs."""
        self.documents = self._generate_documents()
        self.user_logs = self._generate_user_logs()
        return self.documents, self.user_logs

    def _generate_documents(self):
        """Generates 20 mock documents (10 Tech, 10 Sports)."""
        docs = []
        
        # Tech Templates
        tech_titles = [
            "AI Revolution in 2024", "Python 3.12 New Features", "Quantum Computing Breakthrough",
            "The Future of Cloud Computing", "Cybersecurity Trends", "Machine Learning Basics",
            "Blockchain Beyond Crypto", "5G Network Expansion", "VR and AR Developments",
            "Smart Home IoT Devices", "SpaceX Starship Launch", "Rust vs Go for Backend",
            "Advances in Robotics", "Sustainable Energy Tech", "Digital Twin Technology",
            "Web3 and Metaverse", "Data Science Career Path", "GPU Shortage Updates",
            "Apple Vision Pro Review", "Android 15 Features"
        ]
        tech_contents = [
            "Artificial Intelligence is reshaping industries with generative models.",
            "Python 3.12 introduces performance improvements and better error messages.",
            "Scientists achieve stable quantum bits at room temperature.",
            "Cloud providers are shifting towards serverless architectures.",
            "Zero trust architecture is becoming the standard for cybersecurity.",
            "Supervised and unsupervised learning are core ML concepts.",
            "Blockchain technology is being adopted for supply chain management.",
            "5G networks enable faster mobile internet and low latency.",
            "Virtual Reality headsets are becoming lighter and more affordable.",
            "Internet of Things devices are making homes more automated.",
            "The massive rocket achieved orbit for the first time.",
            "Comparing memory safety and concurrency models.",
            "New humanoid robots are learning to perform household tasks.",
            "Solar panel efficiency hits a new record high.",
            "Creating virtual replicas of physical systems for optimization.",
            "Decentralized web technologies are evolving slowly.",
            "What skills do you need to become a data scientist in 2024?",
            "Demand for AI chips continues to outstrip supply.",
            "Spatial computing enters a new era with high-res displays.",
            "New privacy features and UI updates in the latest Android."
        ]

        # Sports Templates
        sports_titles = [
            "NBA Finals Highlights", "World Cup 2026 Predictions", "Olympics Medal Count",
            "Tennis Grand Slam Results", "F1 Grand Prix Summary", "Premier League Transfer News",
            "NFL Super Bowl Analysis", "Cricket World Cup Update", "Marathon Training Tips",
            "Swimming World Records", "LeBron James Record", "Messi's New Club Impact",
            "Tour de France Stage Winner", "UFC Championship Fight", "Golf Masters Tournament",
            "Rugby World Cup Final", "Winter X Games Highlights", "Baseball World Series",
            "Volleyball Nations League", "Badminton All England Open"
        ]
        sports_contents = [
            "The Celtics dominated the final game with defense.",
            "Experts predict a strong showing from South American teams.",
            "USA leads the gold medal count in the summer games.",
            "Djokovic secures another major title in a thrilling match.",
            "Verstappen wins again in a rainy Grand Prix.",
            "Top clubs are spending record amounts on new strikers.",
            "The Chiefs' strategy paid off in the final quarter.",
            "India remains undefeated in the group stages.",
            "Consistency is key when preparing for your first marathon.",
            "New swimming records were set in the freestyle event.",
            "The King continues to break scoring records in his 21st season.",
            "Inter Miami sees massive ticket sales spike.",
            "A thrilling sprint finish decided the mountain stage.",
            "The main event ended with a stunning knockout in round 2.",
            "The green jacket was won by a surprise underdog.",
            "South Africa defends their title in a close match.",
            "Snowboarders showed off new tricks in the halfpipe.",
            "The Rangers took home the trophy after a 5-game series.",
            "Brazil and Poland battled for the top spot in the rankings.",
            "Top seeds advanced comfortably to the quarterfinals."
        ]

        # Combine
        # Tech: 1-20
        for i in range(len(tech_titles)):
            docs.append({
                "doc_id": i + 1,
                "title": tech_titles[i],
                "content": tech_contents[i],
                "category": "Tech"
            })
        
        # Sports: 21-40
        for i in range(len(sports_titles)):
            docs.append({
                "doc_id": i + 21,
                "title": sports_titles[i],
                "content": sports_contents[i],
                "category": "Sports"
            })

        return pd.DataFrame(docs)

    def _generate_user_logs(self):
        """Generates user interaction logs."""
        logs = []
        base_time = datetime.now()

        # Helper to add log
        def add_log(user_id, doc_id):
            logs.append({
                "user_id": user_id,
                "doc_id": doc_id,
                "interaction_type": "click",
                "timestamp": base_time - timedelta(minutes=random.randint(1, 1000))
            })

        # User A: Tech Only (Docs 1-20)
        for _ in range(15):
            add_log("User A", random.randint(1, 20))

        # User B: Sports Only (Docs 21-40)
        for _ in range(15):
            add_log("User B", random.randint(21, 40))

        # User C: Mixed (Docs 1-40)
        for _ in range(15):
            add_log("User C", random.randint(1, 40))

        return pd.DataFrame(logs)

    def get_documents(self):
        if self.documents is None:
            self.generate_data()
        return self.documents

    def get_user_logs(self):
        if self.user_logs is None:
            self.generate_data()
        return self.user_logs
