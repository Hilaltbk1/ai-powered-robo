"""
Bireysel Yatırım Tercihi Karar Destek Sistemi
AHP ve TOPSIS yöntemleri ile yatırım araçları sıralaması
"""

import numpy as np
import pandas as pd
from typing import List, Dict, Tuple, Optional
from enum import Enum
import json

class InvestmentType(Enum):
    """Yatırım araçları türleri"""
    MEVDUAT = "mevduat"
    DOVIZ = "döviz"
    ALTIN = "altın"
    HISSESENET = "hisse senedi"
    TAHVIL = "tahvil"
    FON = "yatırım fonu"

class Criterion(Enum):
    """Değerlendirme kriterleri"""
    RISK = "risk"
    GETIRI = "getiri"
    LIKIDITE = "likidite"
    VADE = "vade"
    MALIYET = "maliyet"
    ENFLASYON_KORUMASI = "enflasyon_koruması"

class DecisionSupportSystem:
    """AHP ve TOPSIS yöntemlerini kullanan karar destek sistemi"""
    
    def __init__(self):
        self.criteria = [Criterion.RISK, Criterion.GETIRI, Criterion.LIKIDITE, Criterion.VADE]
        self.investment_types = [
            InvestmentType.MEVDUAT,
            InvestmentType.DOVIZ,
            InvestmentType.ALTIN,
            InvestmentType.HISSESENET,
            InvestmentType.TAHVIL,
            InvestmentType.FON
        ]
        
        # Kriterler için varsayılan AHP matrisi (1-9 ölçeği)
        self.ahp_matrix = self._create_default_ahp_matrix()
        
        # Yatırım araçları için kriter değerleri (1-10 ölçeği)
        self.investment_scores = self._create_default_scores()
    
    def _create_default_ahp_matrix(self) -> np.ndarray:
        """Varsayılan AHP karşılaştırma matrisi oluştur"""
        n = len(self.criteria)
        matrix = np.ones((n, n))
        
        # Risk çok önemli (5), Getiri önemli (3), Likidite orta (1), Vade az önemli (1/3)
        matrix[0, 1] = 5  # Risk vs Getiri
        matrix[0, 2] = 7  # Risk vs Likidite
        matrix[0, 3] = 9  # Risk vs Vade
        
        matrix[1, 2] = 3  # Getiri vs Likidite
        matrix[1, 3] = 5  # Getiri vs Vade
        
        matrix[2, 3] = 3  # Likidite vs Vade
        
        # Matrisi simetrik yap
        for i in range(n):
            for j in range(i+1, n):
                matrix[j, i] = 1 / matrix[i, j]
        
        return matrix
    
    def _create_default_scores(self) -> Dict[InvestmentType, Dict[Criterion, float]]:
        """Yatırım araçları için varsayılan kriter puanları"""
        scores = {
            InvestmentType.MEVDUAT: {
                Criterion.RISK: 1.0,      # Çok düşük risk
                Criterion.GETIRI: 3.0,     # Düşük getiri
                Criterion.LIKIDITE: 9.0,   # Çok yüksek likidite
                Criterion.VADE: 7.0,       # Kısa vade
            },
            InvestmentType.DOVIZ: {
                Criterion.RISK: 5.0,      # Orta risk
                Criterion.GETIRI: 6.0,     # Orta getiri
                Criterion.LIKIDITE: 8.0,   # Yüksek likidite
                Criterion.VADE: 5.0,       # Orta vade
            },
            InvestmentType.ALTIN: {
                Criterion.RISK: 4.0,      # Düşük-orta risk
                Criterion.GETIRI: 7.0,     # İyi getiri
                Criterion.LIKIDITE: 6.0,    # Orta likidite
                Criterion.VADE: 8.0,       # Uzun vade
            },
            InvestmentType.HISSESENET: {
                Criterion.RISK: 9.0,      # Çok yüksek risk
                Criterion.GETIRI: 8.0,     # Yüksek getiri
                Criterion.LIKIDITE: 7.0,   # İyi likidite
                Criterion.VADE: 6.0,       # Orta-uzun vade
            },
            InvestmentType.TAHVIL: {
                Criterion.RISK: 2.0,      # Düşük risk
                Criterion.GETIRI: 4.0,     # Düşük-orta getiri
                Criterion.LIKIDITE: 5.0,   # Orta likidite
                Criterion.VADE: 9.0,       # Uzun vade
            },
            InvestmentType.FON: {
                Criterion.RISK: 6.0,      # Orta-yüksek risk
                Criterion.GETIRI: 7.0,     # İyi getiri
                Criterion.LIKIDITE: 4.0,   # Düşük likidite
                Criterion.VADE: 4.0,       # Kısa-orta vade
            }
        }
        return scores
    
    def calculate_ahp_weights(self, comparison_matrix: Optional[np.ndarray] = None) -> Dict[Criterion, float]:
        """AHP yöntemi ile kriter ağırlıklarını hesapla"""
        if comparison_matrix is None:
            comparison_matrix = self.ahp_matrix
        
        n = len(self.criteria)
        
        # Matrisin normalizasyonu
        normalized_matrix = comparison_matrix / comparison_matrix.sum(axis=0)
        
        # Satır ortalamaları (ağırlıklar)
        weights = normalized_matrix.mean(axis=1)
        
        # Tutarlılık oranı kontrolü
        consistency_ratio = self._check_consistency(comparison_matrix, weights)
        
        # Ağırlıkları sözlük olarak döndür (float'a çevir)
        weight_dict = {self.criteria[i]: float(weights[i]) for i in range(n)}
        
        # NumPy değerlerini Python native tiplerine çevir
        return {
            "weights": weight_dict,
            "consistency_ratio": float(consistency_ratio),
            "is_consistent": bool(consistency_ratio < 0.1)
        }
    
    def _check_consistency(self, matrix: np.ndarray, weights: np.ndarray) -> float:
        """AHP tutarlılık oranını hesapla"""
        n = len(self.criteria)
        
        # Maksimum özdeğer
        weighted_sum = matrix @ weights
        lambda_max = np.mean(weighted_sum / weights)
        
        # Tutarlılık indeksi
        ci = (lambda_max - n) / (n - 1)
        
        # Rastgele indeks (RI) değerleri
        ri_values = {
            1: 0, 2: 0, 3: 0.58, 4: 0.9, 5: 1.12,
            6: 1.24, 7: 1.32, 8: 1.41, 9: 1.45, 10: 1.49
        }
        
        ri = ri_values.get(n, 1.49)
        cr = ci / ri if ri > 0 else 0
        
        return cr
    
    def calculate_topsis(self, weights: Dict[Criterion, float], 
                        scenario: str = "normal") -> List[Dict]:
        """TOPSIS yöntemi ile yatırım araçlarını sırala"""
        
        # Senaryoya göre ağırlıkları ayarla
        adjusted_weights = self._adjust_weights_for_scenario(weights, scenario)
        
        # Karar matrisini oluştur
        decision_matrix = self._create_decision_matrix()
        
        # Normalize edilmiş karar matrisi
        normalized_matrix = decision_matrix / np.sqrt((decision_matrix**2).sum(axis=0))
        
        # Ağırlıklı normalize matris
        weight_vector = np.array([adjusted_weights[c] for c in self.criteria])
        weighted_matrix = normalized_matrix * weight_vector
        
        # İdeal ve negatif ideal çözümler
        ideal_best = weighted_matrix.max(axis=0)
        ideal_worst = weighted_matrix.min(axis=0)
        
        # Her alternatifin ideal çözümlere uzaklıkları
        distances_to_best = np.sqrt(((weighted_matrix - ideal_best)**2).sum(axis=1))
        distances_to_worst = np.sqrt(((weighted_matrix - ideal_worst)**2).sum(axis=1))
        
        # Göreceli yakınlık katsayısı
        closeness_coefficient = distances_to_worst / (distances_to_best + distances_to_worst)
        
        # Sıralama sonuçlarını oluştur
        results = []
        for i, inv_type in enumerate(self.investment_types):
            results.append({
                "investment_type": inv_type.value,
                "score": float(closeness_coefficient[i]),
                "rank": 0,  # Geçici değer
                "details": {
                    criterion.value: float(decision_matrix[i, j]) 
                    for j, criterion in enumerate(self.criteria)
                }
            })
        
        # Sıralama yap (yüksek skor daha iyi)
        results.sort(key=lambda x: x["score"], reverse=True)
        for i, result in enumerate(results):
            result["rank"] = i + 1
        
        return results
    
    def _create_decision_matrix(self) -> np.ndarray:
        """Karar matrisini oluştur"""
        n_investments = len(self.investment_types)
        n_criteria = len(self.criteria)
        
        matrix = np.zeros((n_investments, n_criteria))
        
        for i, inv_type in enumerate(self.investment_types):
            for j, criterion in enumerate(self.criteria):
                matrix[i, j] = self.investment_scores[inv_type][criterion]
        
        return matrix
    
    def _adjust_weights_for_scenario(self, weights: Dict[Criterion, float], 
                                    scenario: str) -> Dict[Criterion, float]:
        """Senaryoya göre ağırlıkları ayarla"""
        adjusted_weights = weights.copy()
        
        if scenario == "risk_onemsiz":
            # Risk önemli değilse, risk ağırlığını azalt
            total_weight = sum(adjusted_weights.values())
            risk_weight = adjusted_weights[Criterion.RISK]
            
            # Risk ağırlığını %80 azalt
            reduction = risk_weight * 0.8
            adjusted_weights[Criterion.RISK] = risk_weight - reduction
            
            # Diğer kriterlere dağıt
            other_criteria = [c for c in self.criteria if c != Criterion.RISK]
            for criterion in other_criteria:
                adjusted_weights[criterion] += reduction / len(other_criteria)
        
        elif scenario == "getiri_odakli":
            # Getiri odaklı
            adjusted_weights[Criterion.GETIRI] *= 1.5
            adjusted_weights[Criterion.RISK] *= 0.7
        
        elif scenario == "guvenli":
            # Güvenli yatırım
            adjusted_weights[Criterion.RISK] *= 1.5
            adjusted_weights[Criterion.GETIRI] *= 0.7
        
        # Normalize et
        total = sum(adjusted_weights.values())
        adjusted_weights = {k: v/total for k, v in adjusted_weights.items()}
        
        return adjusted_weights
    
    def analyze_scenarios(self, weights: Dict[Criterion, float]) -> Dict[str, List[Dict]]:
        """Farklı senaryoları analiz et"""
        scenarios = ["normal", "risk_onemsiz", "getiri_odakli", "guvenli"]
        
        results = {}
        for scenario in scenarios:
            results[scenario] = self.calculate_topsis(weights, scenario)
        
        return results
    
    def get_investment_details(self) -> Dict:
        """Yatırım araçları detaylarını getir"""
        details = {}
        for inv_type in self.investment_types:
            details[inv_type.value] = {
                "description": self._get_investment_description(inv_type),
                "scores": self.investment_scores[inv_type],
                "advantages": self._get_advantages(inv_type),
                "disadvantages": self._get_disadvantages(inv_type)
            }
        return details
    
    def _get_investment_description(self, inv_type: InvestmentType) -> str:
        """Yatırım aracı açıklaması"""
        descriptions = {
            InvestmentType.MEVDUAT: "Bankalarda açılan vadeli veya vadesiz mevduat hesapları",
            InvestmentType.DOVIZ: "Döviz (USD, EUR vb.) alım-satımı",
            InvestmentType.ALTIN: "Altın (gram, çeyrek, tam) yatırımı",
            InvestmentType.HISSESENET: "Borsada işlem gören hisse senetleri",
            InvestmentType.TAHVIL: "Devlet veya özel sektör tahvilleri",
            InvestmentType.FON: "Yatırım fonları (hisse, tahvil, karma fonlar)"
        }
        return descriptions.get(inv_type, "")
    
    def _get_advantages(self, inv_type: InvestmentType) -> List[str]:
        """Yatırım aracı avantajları"""
        advantages = {
            InvestmentType.MEVDUAT: ["Güvenli", "Likiditesi yüksek", "Devlet garantisi"],
            InvestmentType.DOVIZ: ["Enflasyona karşı koruma", "Küresel likidite"],
            InvestmentType.ALTIN: ["Güvenli liman", "Enflasyon koruması", "Küresel değer"],
            InvestmentType.HISSESENET: ["Yüksek getiri potansiyeli", "Borsa likiditesi"],
            InvestmentType.TAHVIL: ["Düzenli gelir", "Göreceli güvenlik"],
            InvestmentType.FON: ["Profesyonel yönetim", "Diversifikasyon", "Kolay erişim"]
        }
        return advantages.get(inv_type, [])
    
    def _get_disadvantages(self, inv_type: InvestmentType) -> List[str]:
        """Yatırım aracı dezavantajları"""
        disadvantages = {
            InvestmentType.MEVDUAT: ["Düşük getiri", "Enflasyon riski"],
            InvestmentType.DOVIZ: ["Kur riski", "Faiz getirisi yok"],
            InvestmentType.ALTIN: ["Saklama maliyeti", "Getirisi düzensiz"],
            InvestmentType.HISSESENET: ["Yüksek volatilite", "Piyasa riski"],
            InvestmentType.TAHVIL: ["Faiz riski", "Enflasyon riski"],
            InvestmentType.FON: ["Yönetim ücreti", "Piyasa riski"]
        }
        return disadvantages.get(inv_type, [])

# Kullanım örneği
if __name__ == "__main__":
    dss = DecisionSupportSystem()
    
    # AHP ağırlıklarını hesapla
    ahp_result = dss.calculate_ahp_weights()
    print("AHP Ağırlıkları:")
    for criterion, weight in ahp_result["weights"].items():
        print(f"  {criterion.value}: {weight:.3f}")
    print(f"Tutarlılık Oranı: {ahp_result['consistency_ratio']:.3f}")
    
    # TOPSIS analizi
    topsis_results = dss.calculate_topsis(ahp_result["weights"])
    print("\nTOPSIS Sıralaması:")
    for result in topsis_results:
        print(f"  {result['rank']}. {result['investment_type']}: {result['score']:.3f}")
    
    # Senaryo analizi
    scenarios = dss.analyze_scenarios(ahp_result["weights"])
    print("\nSenaryo Analizi:")
    for scenario, results in scenarios.items():
        print(f"\n{scenario}:")
        for result in results[:3]:  # İlk 3'ü göster
            print(f"  {result['rank']}. {result['investment_type']}")