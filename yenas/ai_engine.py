# core/ai_engine.py
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from .models import FaultRecord
import numpy as np

def get_similar_fault_suggestions(new_description, top_n=3):
    """
    Yeni arıza tanımına en çok benzeyen geçmiş kayıtları bulur
    ve bu kayıtların çözümlerini döndürür.
    """
    # 1. Çözülmüş arıza kayıtlarını çek
    past_faults = FaultRecord.objects.filter(is_resolved=True).exclude(solution='')
    if not past_faults.exists():
        return []

    # 2. Geçmiş tanımları ve çözümleri listele
    descriptions = [f.description for f in past_faults]
    solutions = [f.solution for f in past_faults]

    # 3. TF-IDF vektörleştiriciyi eğit (yeni tanım + geçmiş tanımlar)
    vectorizer = TfidfVectorizer(stop_words=None) # Türkçe stop words eklenebilir
    tfidf_matrix = vectorizer.fit_transform(descriptions + [new_description])

    # 4. Yeni tanımın vektörü ile geçmiş tanımların vektörleri arasındaki benzerliği hesapla
    # Son satır yeni tanıma ait olduğu için onu ayrı alıyoruz
    cosine_similarities = cosine_similarity(tfidf_matrix[-1], tfidf_matrix[:-1]).flatten()

    # 5. En yüksek benzerliğe sahip ilk N kaydı bul
    related_indices = cosine_similarities.argsort()[-top_n:][::-1]

    suggestions = []
    for idx in related_indices:
        if cosine_similarities[idx] > 0.1: # Çok alakasız sonuçları filtrele
            suggestions.append({
                'description': descriptions[idx],
                'solution': solutions[idx],
                'similarity': round(float(cosine_similarities[idx]) * 100, 1)
            })
    return suggestions