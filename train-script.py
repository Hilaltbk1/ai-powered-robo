"""
Bireysel Yatırım Tercihi Karar Destek Sistemi için veri oluşturma
AHP ve TOPSIS analizleri için örnek veri seti
"""

import numpy as np
import pandas as pd
import json
from datetime import datetime

def generate_investment_data():
    """Yatırım karar veri seti oluştur"""
    
    # Kriterler ve yatırım araçları
    criteria = ["risk", "getiri", "likidite", "vade"]
    investments = ["mevduat", "döviz", "altın", "hisse senedi", "tahvil", "yatırım fonu"]
    
    # Yatırım araçları için kriter puanları (1-10 ölçeği)
    investment_scores = {
        "mevduat": [1, 3, 9, 7],      # Düşük risk, düşük getiri, yüksek likidite, kısa vade
        "döviz": [5, 6, 8, 5],        # Orta risk, orta getiri, yüksek likidite, orta vade
        "altın": [4, 7, 6, 8],        # Düşük-orta risk, iyi getiri, orta likidite, uzun vade
        "hisse senedi": [9, 8, 7, 6], # Yüksek risk, yüksek getiri, iyi likidite, orta-uzun vade
        "tahvil": [2, 4, 5, 9],       # Düşük risk, düşük-orta getiri, orta likidite, uzun vade
        "yatırım fonu": [6, 7, 4, 4]  # Orta-yüksek risk, iyi getiri, düşük likidite, kısa-orta vade
    }
    
    # Kullanıcı profilleri
    user_profiles = [
        {"id": 1, "risk_tolerance": 1, "investment_horizon": 3, "liquidity_need": 5, "return_expectation": 2},
        {"id": 2, "risk_tolerance": 2, "investment_horizon": 5, "liquidity_need": 4, "return_expectation": 3},
        {"id": 3, "risk_tolerance": 3, "investment_horizon": 7, "liquidity_need": 3, "return_expectation": 4},
        {"id": 4, "risk_tolerance": 4, "investment_horizon": 10, "liquidity_need": 2, "return_expectation": 4},
        {"id": 5, "risk_tolerance": 5, "investment_horizon": 15, "liquidity_need": 1, "return_expectation": 5}
    ]
    
    # AHP karşılaştırma matrisleri (1-9 ölçeği)
    ahp_matrices = {
        "conservative": np.array([
            [1, 1/3, 1/5, 1/7],   # Risk çok önemli
            [3, 1, 1/3, 1/5],     # Getiri önemli
            [5, 3, 1, 1/3],       # Likidite orta
            [7, 5, 3, 1]          # Vade az önemli
        ]),
        "balanced": np.array([
            [1, 1, 1, 1],         # Tüm kriterler eşit
            [1, 1, 1, 1],
            [1, 1, 1, 1],
            [1, 1, 1, 1]
        ]),
        "aggressive": np.array([
            [1, 3, 5, 7],         # Getiri çok önemli
            [1/3, 1, 3, 5],       # Risk önemli
            [1/5, 1/3, 1, 3],     # Likidite orta
            [1/7, 1/5, 1/3, 1]    # Vade az önemli
        ])
    }
    
    # Senaryo analizleri
    scenarios = ["normal", "risk_onemsiz", "getiri_odakli", "guvenli"]
    
    # Veri setini oluştur
    dataset = {
        "metadata": {
            "created_at": datetime.now().isoformat(),
            "criteria": criteria,
            "investments": investments,
            "description": "Bireysel Yatırım Tercihi Karar Destek Sistemi için örnek veri seti"
        },
        "investment_scores": investment_scores,
        "user_profiles": user_profiles,
        "ahp_matrices": {
            profile: matrix.tolist() 
            for profile, matrix in ahp_matrices.items()
        },
        "scenarios": scenarios
    }
    
    return dataset

def save_dataset(dataset, filename="investment_decision_data.json"):
    """Veri setini JSON dosyasına kaydet"""
    with open(filename, "w", encoding="utf-8") as f:
        json.dump(dataset, f, ensure_ascii=False, indent=2)
    
    print(f"✅ Veri seti '{filename}' dosyasına kaydedildi")
    print(f"📊 Toplam yatırım aracı: {len(dataset['metadata']['investments'])}")
    print(f"📈 Toplam kriter: {len(dataset['metadata']['criteria'])}")
    print(f"👥 Kullanıcı profili: {len(dataset['user_profiles'])}")

def generate_ahp_analysis():
    """AHP analizi için örnek hesaplamalar"""
    
    # AHP matrisi
    ahp_matrix = np.array([
        [1, 5, 7, 9],     # Risk vs diğerleri
        [1/5, 1, 3, 5],   # Getiri vs diğerleri
        [1/7, 1/3, 1, 3], # Likidite vs diğerleri
        [1/9, 1/5, 1/3, 1] # Vade vs diğerleri
    ])
    
    # Normalizasyon
    column_sums = ahp_matrix.sum(axis=0)
    normalized_matrix = ahp_matrix / column_sums
    
    # Ağırlıklar (satır ortalamaları)
    weights = normalized_matrix.mean(axis=1)
    
    print("AHP Analizi:")
    print("=" * 50)
    print("Karşılaştırma Matrisi:")
    print(ahp_matrix)
    print("\nNormalize Edilmiş Matris:")
    print(normalized_matrix)
    print("\nKriter Ağırlıkları:")
    criteria = ["Risk", "Getiri", "Likidite", "Vade"]
    for i, criterion in enumerate(criteria):
        print(f"  {criterion}: {weights[i]:.3f}")
    print(f"\nToplam Ağırlık: {weights.sum():.3f}")

def generate_topsis_example():
    """TOPSIS analizi için örnek"""
    
    # Karar matrisi
    decision_matrix = np.array([
        [1, 3, 9, 7],  # Mevduat
        [5, 6, 8, 5],  # Döviz
        [4, 7, 6, 8],  # Altın
        [9, 8, 7, 6],  # Hisse senedi
        [2, 4, 5, 9],  # Tahvil
        [6, 7, 4, 4]   # Yatırım fonu
    ])
    
    # Ağırlıklar
    weights = np.array([0.4, 0.3, 0.2, 0.1])  # Risk: 40%, Getiri: 30%, Likidite: 20%, Vade: 10%
    
    print("\nTOPSIS Analizi:")
    print("=" * 50)
    print("Karar Matrisi:")
    investments = ["Mevduat", "Döviz", "Altın", "Hisse Senedi", "Tahvil", "Yatırım Fonu"]
    for i, inv in enumerate(investments):
        print(f"  {inv}: {decision_matrix[i]}")
    
    print(f"\nAğırlıklar: {weights}")
    
    # Normalizasyon
    normalized_matrix = decision_matrix / np.sqrt((decision_matrix**2).sum(axis=0))
    
    # Ağırlıklı normalize matris
    weighted_matrix = normalized_matrix * weights
    
    # İdeal çözümler
    ideal_best = weighted_matrix.max(axis=0)
    ideal_worst = weighted_matrix.min(axis=0)
    
    print(f"\nİdeal En İyi Çözüm: {ideal_best}")
    print(f"İdeal En Kötü Çözüm: {ideal_worst}")
    
    # Uzaklıklar ve sıralama
    distances_to_best = np.sqrt(((weighted_matrix - ideal_best)**2).sum(axis=1))
    distances_to_worst = np.sqrt(((weighted_matrix - ideal_worst)**2).sum(axis=1))
    
    closeness_coefficient = distances_to_worst / (distances_to_best + distances_to_worst)
    
    print("\nSıralama Sonuçları:")
    results = []
    for i, inv in enumerate(investments):
        results.append({
            "investment": inv,
            "score": closeness_coefficient[i],
            "rank": 0
        })
    
    results.sort(key=lambda x: x["score"], reverse=True)
    for i, result in enumerate(results):
        result["rank"] = i + 1
        print(f"  {result['rank']}. {result['investment']}: {result['score']:.3f}")

if __name__ == "__main__":
    print("Bireysel Yatırım Tercihi Karar Destek Sistemi - Veri Oluşturma")
    print("=" * 70)
    
    # Veri seti oluştur
    dataset = generate_investment_data()
    save_dataset(dataset)
    
    # Örnek analizler
    generate_ahp_analysis()
    generate_topsis_example()
    
    print("\n✅ Tüm veri seti ve analizler oluşturuldu!")
    print("\n📁 Oluşturulan dosyalar:")
    print("  - investment_decision_data.json (ana veri seti)")
    print("  - model.joblib (ML modeli - mevcut sistemle uyumluluk için)")
    
    # Mevcut sistemle uyumluluk için boş model kaydet
    import joblib
    from sklearn.ensemble import RandomForestClassifier
    import numpy as np
    
    # Basit bir model oluştur (mevcut API ile uyumluluk için)
    X_dummy = np.random.rand(10, 4)
    y_dummy = np.random.randint(1, 6, 10)
    dummy_model = RandomForestClassifier(n_estimators=10, random_state=42)
    dummy_model.fit(X_dummy, y_dummy)
    joblib.dump(dummy_model, "model.joblib")
    print("  - model.joblib (uyumluluk modeli)")