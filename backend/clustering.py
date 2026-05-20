"""
CivicResolve AI — Semantic Complaint Clustering
Groups similar complaints using TF-IDF vectorization and cosine similarity.
"""
import re
import math
from collections import Counter, defaultdict


def tokenize(text):
    """Simple tokenizer."""
    text = text.lower().strip()
    text = re.sub(r'[^\w\s]', '', text)
    stop_words = {'the', 'a', 'an', 'is', 'are', 'was', 'were', 'be', 'been', 'being',
                  'have', 'has', 'had', 'do', 'does', 'did', 'will', 'would', 'could',
                  'should', 'may', 'might', 'can', 'shall', 'to', 'of', 'in', 'for',
                  'on', 'with', 'at', 'by', 'from', 'as', 'into', 'through', 'during',
                  'before', 'after', 'above', 'below', 'between', 'out', 'off', 'over',
                  'under', 'again', 'further', 'then', 'once', 'here', 'there', 'when',
                  'where', 'why', 'how', 'all', 'each', 'every', 'both', 'few', 'more',
                  'most', 'other', 'some', 'such', 'no', 'nor', 'not', 'only', 'own',
                  'same', 'so', 'than', 'too', 'very', 'and', 'but', 'or', 'if', 'this',
                  'that', 'these', 'those', 'i', 'me', 'my', 'we', 'our', 'you', 'your',
                  'he', 'him', 'his', 'she', 'her', 'it', 'its', 'they', 'them', 'their'}
    words = text.split()
    return [w for w in words if w not in stop_words and len(w) > 1]


def compute_tfidf(documents):
    """Compute TF-IDF vectors for a list of documents."""
    # Tokenize all docs
    tokenized = [tokenize(doc) for doc in documents]
    n_docs = len(documents)

    if n_docs == 0:
        return [], {}

    # Document frequency
    df = Counter()
    for tokens in tokenized:
        unique = set(tokens)
        for word in unique:
            df[word] += 1

    # Build vocabulary
    vocab = sorted(df.keys())
    word_to_idx = {w: i for i, w in enumerate(vocab)}

    # Compute TF-IDF vectors
    vectors = []
    for tokens in tokenized:
        tf = Counter(tokens)
        vec = [0.0] * len(vocab)
        for word, count in tf.items():
            if word in word_to_idx:
                idx = word_to_idx[word]
                tf_val = count / max(len(tokens), 1)
                idf_val = math.log(n_docs / max(df[word], 1)) + 1
                vec[idx] = tf_val * idf_val
        vectors.append(vec)

    return vectors, vocab


def cosine_similarity(vec_a, vec_b):
    """Compute cosine similarity between two vectors."""
    dot = sum(a * b for a, b in zip(vec_a, vec_b))
    mag_a = math.sqrt(sum(a * a for a in vec_a))
    mag_b = math.sqrt(sum(b * b for b in vec_b))
    if mag_a == 0 or mag_b == 0:
        return 0.0
    return dot / (mag_a * mag_b)


def cluster_complaints(complaints, threshold=0.3):
    """Cluster complaints by semantic similarity.

    Args:
        complaints: list of dicts with at least 'id' and 'text' keys
        threshold: cosine similarity threshold for clustering (0-1)

    Returns:
        dict of cluster_id -> list of complaint dicts with similarity scores
    """
    if not complaints:
        return {}

    texts = [c.get('anonymized_text', c.get('text', '')) for c in complaints]
    vectors, vocab = compute_tfidf(texts)

    if not vectors:
        return {}

    n = len(complaints)
    assigned = [-1] * n
    cluster_id = 0
    clusters = defaultdict(list)

    for i in range(n):
        if assigned[i] != -1:
            continue
        # Start new cluster
        assigned[i] = cluster_id
        clusters[cluster_id].append({
            **complaints[i],
            "similarity": 1.0,
            "is_centroid": True
        })

        # Find similar complaints
        for j in range(i + 1, n):
            if assigned[j] != -1:
                continue
            sim = cosine_similarity(vectors[i], vectors[j])
            if sim >= threshold:
                assigned[j] = cluster_id
                clusters[cluster_id].append({
                    **complaints[j],
                    "similarity": round(sim, 3),
                    "is_centroid": False
                })

        cluster_id += 1

    return dict(clusters)


def get_cluster_summary(cluster):
    """Generate a human-readable summary of a cluster."""
    if not cluster:
        return "Empty cluster"

    texts = [c.get('anonymized_text', c.get('text', '')) for c in cluster]
    all_words = []
    for text in texts:
        all_words.extend(tokenize(text))

    top_words = Counter(all_words).most_common(5)
    keywords = ', '.join([w for w, _ in top_words])
    count = len(cluster)

    categories = Counter(c.get('category', 'Unknown') for c in cluster)
    top_category = categories.most_common(1)[0][0] if categories else 'Unknown'

    return {
        "count": count,
        "keywords": keywords,
        "primary_category": top_category,
        "description": f"{count} related complaints about {keywords} ({top_category})"
    }


def find_duplicates(complaints, threshold=0.5):
    """Find duplicate complaints using high similarity threshold.

    Unlike cluster_complaints (threshold=0.3 for related issues),
    this uses a much higher threshold to identify true duplicates.

    Args:
        complaints: list of dicts with at least 'id' and 'text' keys
        threshold: cosine similarity threshold (0.75 = likely duplicate)

    Returns:
        list of duplicate groups, each with members and similarity scores
    """
    if len(complaints) < 2:
        return []

    texts = [c.get('anonymized_text', c.get('text', '')) for c in complaints]
    vectors, vocab = compute_tfidf(texts)

    if not vectors:
        return []

    n = len(complaints)
    used = set()
    groups = []

    for i in range(n):
        if i in used:
            continue

        group_members = [{
            "id": complaints[i].get('id'),
            "text": (complaints[i].get('text', ''))[:200],
            "user_id": complaints[i].get('user_id'),
            "category": complaints[i].get('category', ''),
            "priority": complaints[i].get('priority', ''),
            "status": complaints[i].get('status', ''),
            "created_at": complaints[i].get('created_at', ''),
            "similarity": 1.0,
            "is_original": True
        }]

        for j in range(i + 1, n):
            if j in used:
                continue
            sim = cosine_similarity(vectors[i], vectors[j])
            if sim >= threshold:
                used.add(j)
                same_user = complaints[i].get('user_id') == complaints[j].get('user_id')
                group_members.append({
                    "id": complaints[j].get('id'),
                    "text": (complaints[j].get('text', ''))[:200],
                    "user_id": complaints[j].get('user_id'),
                    "category": complaints[j].get('category', ''),
                    "priority": complaints[j].get('priority', ''),
                    "status": complaints[j].get('status', ''),
                    "created_at": complaints[j].get('created_at', ''),
                    "similarity": round(sim, 3),
                    "same_user": same_user,
                    "is_original": False
                })

        if len(group_members) > 1:
            used.add(i)
            # Summarize group
            categories = Counter(m.get('category', '') for m in group_members)
            top_cat = categories.most_common(1)[0][0] if categories else 'Unknown'

            all_text = ' '.join(m.get('text', '') for m in group_members)
            top_words = Counter(tokenize(all_text)).most_common(5)
            keywords = ', '.join([w for w, _ in top_words])

            groups.append({
                "group_id": len(groups) + 1,
                "count": len(group_members),
                "avg_similarity": round(
                    sum(m["similarity"] for m in group_members if not m["is_original"])
                    / max(len(group_members) - 1, 1), 3
                ),
                "category": top_cat,
                "keywords": keywords,
                "members": group_members
            })

    # Sort by count descending
    groups.sort(key=lambda g: g["count"], reverse=True)
    return groups
