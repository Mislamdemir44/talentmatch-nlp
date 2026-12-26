"""CV'lerde ve ilanlarda aranan beceriler: görünen ad -> yazılış biçimleri."""
import re

SKILLS = {
    "Python": ["python"], "Java": ["java"], "JavaScript": ["javascript", "js"], "TypeScript": ["typescript"],
    "C": ["c dili", "c language"], "C++": ["c++"], "C#": ["c#", "csharp"], "Go": ["golang"], "Rust": ["rust"],
    "PHP": ["php"], "Ruby": ["ruby"], "Kotlin": ["kotlin"], "Swift": ["swift"], "R": ["r dili", "r programming"],
    "SQL": ["sql"], "PostgreSQL": ["postgresql", "postgres"], "MySQL": ["mysql"], "SQL Server": ["sql server", "mssql"],
    "MongoDB": ["mongodb"], "Redis": ["redis"], "Elasticsearch": ["elasticsearch"],
    ".NET": [".net", "dotnet"], "ASP.NET Core": ["asp.net core", "asp.net"], "Entity Framework": ["entity framework", "ef core"],
    "Spring": ["spring boot", "spring"], "Django": ["django"], "Flask": ["flask"], "FastAPI": ["fastapi"],
    "Node.js": ["node.js", "nodejs"], "React": ["react", "react.js"], "Angular": ["angular"], "Vue": ["vue", "vue.js"],
    "HTML": ["html", "html5"], "CSS": ["css", "css3"], "REST API": ["rest api", "restful"], "GraphQL": ["graphql"],
    "Docker": ["docker"], "Kubernetes": ["kubernetes", "k8s"], "AWS": ["aws"], "Azure": ["azure"], "Google Cloud": ["gcp", "google cloud"],
    "Linux": ["linux"], "Git": ["git"], "CI/CD": ["ci/cd", "github actions", "gitlab ci", "jenkins"],
    "Makine öğrenmesi": ["machine learning", "makine öğrenmesi", "makine öğrenimi"],
    "Derin öğrenme": ["deep learning", "derin öğrenme"],
    "Doğal dil işleme": ["nlp", "natural language processing", "doğal dil işleme"],
    "Görüntü işleme": ["computer vision", "görüntü işleme", "opencv"], "LLM": ["llm", "large language model", "büyük dil modeli"],
    "PyTorch": ["pytorch"], "TensorFlow": ["tensorflow"], "scikit-learn": ["scikit-learn", "sklearn"],
    "Pandas": ["pandas"], "NumPy": ["numpy"], "Hugging Face": ["hugging face", "huggingface"],
    "Power BI": ["power bi"], "Tableau": ["tableau"], "Excel": ["excel"], "Scrum": ["scrum", "agile", "çevik"],
}

# Harf, rakam ve + # simgeleri kelimenin parçasıdır: "Java" araması "JavaScript"i, "C" ise "C++"ı bulmaz.
_PATTERNS = {
    skill: re.compile("|".join(rf"(?<![\w+#.]){re.escape(name)}(?![\w+#])" for name in names), re.IGNORECASE)
    for skill, names in SKILLS.items()
}


def find_skills(text: str) -> list[str]:
    return [skill for skill, pattern in _PATTERNS.items() if pattern.search(text)]
