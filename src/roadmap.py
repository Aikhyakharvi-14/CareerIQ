
LEARNING_RESOURCES = {
    "python": {
        "objective": "Learn Python fundamentals, functions, data structures and libraries.",
        "resource": "Python Official Tutorial",
        "url": "https://docs.python.org/3/tutorial/",
        "task": "Write a Python program to analyse a small dataset.",
        "duration": "1 week"
    },
    "sql": {
        "objective": "Learn queries, joins, filtering, grouping and database operations.",
        "resource": "SQLBolt",
        "url": "https://sqlbolt.com/",
        "task": "Write SQL queries using SELECT, JOIN and GROUP BY.",
        "duration": "1 week"
    },
    "tableau": {
        "objective": "Learn dashboards, charts, filters and data visualization.",
        "resource": "Tableau Training",
        "url": "https://www.tableau.com/learn/training",
        "task": "Build an interactive dashboard using a sample dataset.",
        "duration": "1 week"
    },
    "power bi": {
        "objective": "Learn Power BI, Power Query, data modelling and dashboards.",
        "resource": "Microsoft Power BI Learning",
        "url": "https://learn.microsoft.com/en-us/training/powerplatform/power-bi/",
        "task": "Create a dashboard with at least three visualizations.",
        "duration": "1 week"
    },
    "machine learning": {
        "objective": "Study supervised learning, unsupervised learning and model evaluation.",
        "resource": "Scikit-learn Tutorials",
        "url": "https://scikit-learn.org/stable/tutorial/index.html",
        "task": "Train and evaluate a classification model.",
        "duration": "2 weeks"
    },
    "deep learning": {
        "objective": "Understand neural networks, training and deep learning architectures.",
        "resource": "DeepLearning.AI",
        "url": "https://www.deeplearning.ai/",
        "task": "Build a basic neural network for a prediction task.",
        "duration": "2 weeks"
    },
    "statistics": {
        "objective": "Study probability, distributions, hypothesis testing and statistical analysis.",
        "resource": "Khan Academy Statistics",
        "url": "https://www.khanacademy.org/math/statistics-probability",
        "task": "Perform descriptive statistics and hypothesis testing on a dataset.",
        "duration": "1 week"
    },
    "natural language processing": {
        "objective": "Learn text preprocessing, tokenization and NLP techniques.",
        "resource": "spaCy Course",
        "url": "https://course.spacy.io/",
        "task": "Build a simple text-processing application.",
        "duration": "2 weeks"
    },
    "aws": {
        "objective": "Understand cloud computing, storage and AWS data services.",
        "resource": "AWS Skill Builder",
        "url": "https://skillbuilder.aws/",
        "task": "Explore cloud storage and complete a beginner AWS exercise.",
        "duration": "1 week"
    },
    "apache spark": {
        "objective": "Learn distributed data processing using Apache Spark.",
        "resource": "Apache Spark Documentation",
        "url": "https://spark.apache.org/docs/latest/",
        "task": "Use Spark to process a sample dataset.",
        "duration": "2 weeks"
    }
}


def generate_learning_roadmap(missing_skills):

    roadmap = []

    for index, skill in enumerate(missing_skills[:8]):

        skill_key = skill.lower().strip()

        details = LEARNING_RESOURCES.get(
            skill_key,
            {
                "objective": f"Learn the fundamentals and practical applications of {skill}.",
                "resource": f"{skill} learning resources",
                "url": "https://www.google.com/search?q=" + skill.replace(" ", "+") + "+tutorial",
                "task": f"Complete a small practical project using {skill}.",
                "duration": "1 week"
            }
        )

        roadmap.append({
            "week": index + 1,
            "skill": skill,
            "objective": details["objective"],
            "resource": details["resource"],
            "url": details["url"],
            "task": details["task"],
            "duration": details["duration"]
        })

    return roadmap
