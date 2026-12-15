
from app.agent.query_understanding import QueryUnderstandingEngine


engine = QueryUnderstandingEngine()

queries = [
    "Recommend only iPhone 17 Pro Max",

    "Find Samsung phones under 2000 SAR with at least 8GB RAM",

    "Compare iPhone 16 Pro Max and Samsung Galaxy S25 Ultra",

    "I need a 5G phone with 256GB storage for gaming",
]


for query in queries:

    print("\n" + "=" * 70)
    print("USER QUERY:", query)

    result = engine.understand(query)

    print("\nEXTRACTED INFORMATION:")
    print(result.model_dump_json(indent=4))
