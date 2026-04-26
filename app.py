from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import uvicorn
import numpy as np
import pandas as pd
import joblib
from pydantic import BaseModel
from typing import List, Optional, Dict, Any
import uuid
import json
from datetime import datetime
import os

# Karar destek sistemi modülünü import et
from decision_support import DecisionSupportSystem, Criterion, InvestmentType

app = FastAPI(title="Bireysel Yatırım Tercihi Karar Destek Sistemi")

# CORS middleware ekle - Tüm origin'lere izin ver (credentials olmadan)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Tüm origin'lere izin ver
    allow_credentials=False,  # credentials kullanmıyoruz
    allow_methods=["*"],
    allow_headers=["*"],
)

# Karar destek sistemi örneği oluştur
dss = DecisionSupportSystem()

# Oturum yönetimi için bellek depolama
sessions = {}

# Pydantic modelleri
class AHPComparison(BaseModel):
    """AHP karşılaştırma matrisi için model"""
    criterion1: str
    criterion2: str
    value: float  # 1-9 ölçeği

class UserPreferences(BaseModel):
    """Kullanıcı tercihleri"""
    risk_tolerance: int = 3  # 1-5 ölçeği
    investment_horizon: int = 5  # yıl
    liquidity_need: int = 3  # 1-5 ölçeği
    return_expectation: int = 3  # 1-5 ölçeği
    scenario: str = "normal"  # normal, risk_onemsiz, getiri_odakli, guvenli

class CustomWeights(BaseModel):
    """Özel kriter ağırlıkları"""
    risk_weight: float = 0.3
    return_weight: float = 0.3
    liquidity_weight: float = 0.2
    maturity_weight: float = 0.2

class InvestmentDecisionRequest(BaseModel):
    """Yatırım kararı isteği"""
    preferences: UserPreferences
    custom_weights: Optional[CustomWeights] = None
    ahp_comparisons: Optional[List[AHPComparison]] = None

# CORS için OPTIONS endpoint'i
@app.options("/{path:path}")
async def options_handler(path: str):
    return {"message": "CORS preflight"}

# API endpoint'leri
@app.get("/")
def root():
    return {
        "message": "Bireysel Yatırım Tercihi Karar Destek Sistemi API",
        "description": "AHP ve TOPSIS yöntemleri ile yatırım araçları sıralaması",
        "endpoints": [
            "/start-session",
            "/get-criteria",
            "/get-investment-types",
            "/calculate-ahp",
            "/calculate-topsis",
            "/analyze-scenarios",
            "/get-investment-details"
        ],
        "docs": "/docs"
    }

@app.post("/start-session")
def start_session():
    """Yeni bir karar oturumu başlat"""
    session_id = str(uuid.uuid4())
    
    sessions[session_id] = {
        "session_id": session_id,
        "created_at": datetime.now().isoformat(),
        "preferences": None,
        "ahp_weights": None,
        "topsis_results": None,
        "scenario_analysis": None
    }
    
    return {
        "session_id": session_id,
        "message": "Oturum başlatıldı",
        "next_step": "Tercihlerinizi gönderin: /submit-preferences"
    }

@app.post("/submit-preferences")
def submit_preferences(session_id: str, preferences: UserPreferences):
    """Kullanıcı tercihlerini kaydet"""
    if session_id not in sessions:
        raise HTTPException(status_code=404, detail="Oturum bulunamadı")
    
    sessions[session_id]["preferences"] = preferences.dict()
    
    return {
        "session_id": session_id,
        "message": "Tercihler kaydedildi",
        "next_step": "AHP analizi yapın: /calculate-ahp"
    }

@app.get("/get-criteria")
def get_criteria():
    """Değerlendirme kriterlerini getir"""
    criteria = [{"name": c.value, "description": get_criterion_description(c)} 
                for c in dss.criteria]
    
    return {
        "criteria": criteria,
        "ahp_scale": {
            "1": "Eşit önem",
            "3": "Biraz daha önemli",
            "5": "Çok daha önemli",
            "7": "Çok çok daha önemli",
            "9": "Son derece önemli",
            "reciprocals": "Ters değerler (1/3, 1/5, vb.)"
        }
    }

def get_criterion_description(criterion: Criterion) -> str:
    """Kriter açıklaması"""
    descriptions = {
        Criterion.RISK: "Yatırımın kaybetme olasılığı ve volatilitesi",
        Criterion.GETIRI: "Yatırımdan beklenen getiri oranı",
        Criterion.LIKIDITE: "Yatırımın nakde çevrilebilme kolaylığı",
        Criterion.VADE: "Yatırımın vade süresi ve esnekliği"
    }
    return descriptions.get(criterion, "")

@app.get("/get-investment-types")
def get_investment_types():
    """Yatırım araçlarını getir"""
    investment_types = []
    for inv_type in dss.investment_types:
        investment_types.append({
            "id": inv_type.value,
            "name": get_investment_name(inv_type),
            "category": get_investment_category(inv_type)
        })
    
    return {"investment_types": investment_types}

def get_investment_name(inv_type: InvestmentType) -> str:
    """Yatırım aracı Türkçe adı"""
    names = {
        InvestmentType.MEVDUAT: "Mevduat",
        InvestmentType.DOVIZ: "Döviz",
        InvestmentType.ALTIN: "Altın",
        InvestmentType.HISSESENET: "Hisse Senedi",
        InvestmentType.TAHVIL: "Tahvil",
        InvestmentType.FON: "Yatırım Fonu"
    }
    return names.get(inv_type, inv_type.value)

def get_investment_category(inv_type: InvestmentType) -> str:
    """Yatırım aracı kategorisi"""
    categories = {
        InvestmentType.MEVDUAT: "garantili",
        InvestmentType.DOVIZ: "döviz",
        InvestmentType.ALTIN: "değerli maden",
        InvestmentType.HISSESENET: "sermaye piyasası",
        InvestmentType.TAHVIL: "sabit getirili",
        InvestmentType.FON: "profesyonel"
    }
    return categories.get(inv_type, "diğer")

@app.post("/calculate-ahp")
def calculate_ahp(session_id: str, comparisons: Optional[List[AHPComparison]] = None):
    """AHP analizi yap ve kriter ağırlıklarını hesapla"""
    if session_id not in sessions:
        raise HTTPException(status_code=404, detail="Oturum bulunamadı")
    
    if comparisons:
        # Özel karşılaştırma matrisi oluştur
        ahp_matrix = create_custom_ahp_matrix(comparisons)
        ahp_result = dss.calculate_ahp_weights(ahp_matrix)
    else:
        # Varsayılan matrisi kullan
        ahp_result = dss.calculate_ahp_weights()
    
    sessions[session_id]["ahp_weights"] = ahp_result
    
    return {
        "session_id": session_id,
        "ahp_result": ahp_result,
        "next_step": "TOPSIS analizi yapın: /calculate-topsis"
    }

def create_custom_ahp_matrix(comparisons: List[AHPComparison]) -> np.ndarray:
    """Özel AHP karşılaştırma matrisi oluştur"""
    n = len(dss.criteria)
    matrix = np.ones((n, n))
    
    # Kriter isimlerinden indekslere eşleme
    criterion_to_index = {c.value: i for i, c in enumerate(dss.criteria)}
    
    for comp in comparisons:
        i = criterion_to_index.get(comp.criterion1)
        j = criterion_to_index.get(comp.criterion2)
        
        if i is not None and j is not None:
            matrix[i, j] = comp.value
            matrix[j, i] = 1 / comp.value
    
    return matrix

@app.post("/calculate-topsis")
def calculate_topsis(session_id: str, scenario: str = "normal"):
    """TOPSIS analizi yap ve yatırım araçlarını sırala"""
    if session_id not in sessions:
        raise HTTPException(status_code=404, detail="Oturum bulunamadı")
    
    session = sessions[session_id]
    
    if "ahp_weights" not in session:
        raise HTTPException(status_code=400, detail="Önce AHP analizi yapmalısınız")
    
    # Kullanıcı tercihlerine göre senaryoyu belirle
    preferences = session.get("preferences", {})
    if preferences.get("risk_tolerance", 3) == 1:  # Çok düşük risk toleransı
        scenario = "guvenli"
    elif preferences.get("return_expectation", 3) == 5:  # Çok yüksek getiri beklentisi
        scenario = "getiri_odakli"
    
    # TOPSIS analizi
    weights = session["ahp_weights"]["weights"]
    topsis_results = dss.calculate_topsis(weights, scenario)
    
    sessions[session_id]["topsis_results"] = {
        "scenario": scenario,
        "results": topsis_results
    }
    
    return {
        "session_id": session_id,
        "scenario": scenario,
        "topsis_results": topsis_results,
        "next_step": "Senaryo analizi yapın: /analyze-scenarios"
    }

@app.get("/analyze-scenarios")
def analyze_scenarios(session_id: str):
    """Farklı senaryoları analiz et"""
    if session_id not in sessions:
        raise HTTPException(status_code=404, detail="Oturum bulunamadı")
    
    session = sessions[session_id]
    
    if "ahp_weights" not in session:
        raise HTTPException(status_code=400, detail="Önce AHP analizi yapmalısınız")
    
    weights = session["ahp_weights"]["weights"]
    scenario_results = dss.analyze_scenarios(weights)
    
    sessions[session_id]["scenario_analysis"] = scenario_results
    
    return {
        "session_id": session_id,
        "scenario_analysis": scenario_results,
        "interpretation": get_scenario_interpretation()
    }

def get_scenario_interpretation() -> Dict[str, str]:
    """Senaryo yorumlamaları"""
    return {
        "normal": "Tüm kriterler dengeli değerlendirildi",
        "risk_onemsiz": "Risk faktörü önemsiz kabul edildi",
        "getiri_odakli": "Getiri maksimizasyonu odaklı",
        "guvenli": "Güvenlik ve risk minimizasyonu odaklı"
    }

@app.get("/get-investment-details/{investment_type}")
def get_investment_details(investment_type: str):
    """Yatırım aracı detaylarını getir"""
    try:
        inv_type = InvestmentType(investment_type)
        details = dss.get_investment_details()
        
        if inv_type.value not in details:
            raise HTTPException(status_code=404, detail="Yatırım aracı bulunamadı")
        
        return {
            "investment_type": inv_type.value,
            "details": details[inv_type.value]
        }
    except ValueError:
        raise HTTPException(status_code=400, detail="Geçersiz yatırım aracı türü")

@app.get("/get-recommendation/{session_id}")
def get_recommendation(session_id: str):
    """Tam kapsamlı yatırım önerisi getir"""
    if session_id not in sessions:
        raise HTTPException(status_code=404, detail="Oturum bulunamadı")
    
    session = sessions[session_id]
    
    if "topsis_results" not in session:
        raise HTTPException(status_code=400, detail="Önce TOPSIS analizi yapmalısınız")
    
    topsis_results = session["topsis_results"]["results"]
    preferences = session.get("preferences", {})
    scenario = session["topsis_results"]["scenario"]
    
    # En iyi 3 yatırım aracı
    top_investments = topsis_results[:3]
    
    # Kişiselleştirilmiş öneri oluştur
    recommendation = create_personalized_recommendation(
        top_investments, preferences, scenario
    )
    
    return {
        "session_id": session_id,
        "scenario": scenario,
        "recommendation": recommendation,
        "top_investments": top_investments,
        "all_results": topsis_results
    }

def create_personalized_recommendation(top_investments: List[Dict], 
                                      preferences: Dict, 
                                      scenario: str) -> Dict:
    """Kişiselleştirilmiş yatırım önerisi oluştur"""
    
    # Senaryoya göre başlık
    scenario_titles = {
        "normal": "Dengeli Yatırım Önerisi",
        "risk_onemsiz": "Risk Odaklı Olmayan Öneri",
        "getiri_odakli": "Getiri Odaklı Öneri",
        "guvenli": "Güvenli Yatırım Önerisi"
    }
    
    title = scenario_titles.get(scenario, "Yatırım Önerisi")
    
    # Risk toleransına göre yorum
    risk_tolerance = preferences.get("risk_tolerance", 3)
    if risk_tolerance <= 2:
        risk_comment = "Düşük risk toleransınız göz önüne alındığında, güvenli yatırım araçları önerilmektedir."
    elif risk_tolerance >= 4:
        risk_comment = "Yüksek risk toleransınız göz önüne alındığında, getirisi yüksek yatırım araçları önerilmektedir."
    else:
        risk_comment = "Orta risk toleransınız göz önüne alındığında, dengeli yatırım araçları önerilmektedir."
    
    # Yatırım vadesine göre yorum
    horizon = preferences.get("investment_horizon", 5)
    if horizon <= 3:
        horizon_comment = "Kısa vadeli yatırım hedefiniz için likiditesi yüksek araçlar önerilmektedir."
    elif horizon >= 10:
        horizon_comment = "Uzun vadeli yatırım hedefiniz için getirisi yüksek araçlar önerilmektedir."
    else:
        horizon_comment = "Orta vadeli yatırım hedefiniz için dengeli araçlar önerilmektedir."
    
    # Öneriler
    recommendations = []
    for i, inv in enumerate(top_investments):
        inv_type = InvestmentType(inv["investment_type"])
        recommendations.append({
            "rank": i + 1,
            "investment": get_investment_name(inv_type),
            "score": inv["score"],
            "reason": get_investment_reason(inv_type, scenario)
        })
    
    return {
        "title": title,
        "risk_assessment": risk_comment,
        "horizon_assessment": horizon_comment,
        "scenario_explanation": get_scenario_explanation(scenario),
        "recommendations": recommendations,
        "next_steps": [
            "Önerilen yatırım araçlarını detaylı inceleyin",
            "Risk-getiri dengesini gözden geçirin",
            "Yatırım stratejinizi oluşturun",
            "Uzman danışmanlık almayı düşünün"
        ],
        "disclaimer": "Bu öneriler bilgilendirme amaçlıdır. Yatırım kararlarınızı vermeden önce uzman danışmanlık alınız."
    }

def get_investment_reason(inv_type: InvestmentType, scenario: str) -> str:
    """Yatırım aracı öneri nedeni"""
    reasons = {
        InvestmentType.MEVDUAT: "Düşük risk ve yüksek likidite",
        InvestmentType.DOVIZ: "Enflasyona karşı koruma ve küresel likidite",
        InvestmentType.ALTIN: "Güvenli liman ve değer saklama",
        InvestmentType.HISSESENET: "Yüksek getiri potansiyeli",
        InvestmentType.TAHVIL: "Düzenli gelir ve göreceli güvenlik",
        InvestmentType.FON: "Profesyonel yönetim ve diversifikasyon"
    }
    
    base_reason = reasons.get(inv_type, "")
    
    if scenario == "getiri_odakli":
        return f"{base_reason} - Getiri odaklı senaryo için uygun"
    elif scenario == "guvenli":
        return f"{base_reason} - Güvenlik odaklı senaryo için uygun"
    else:
        return base_reason

def get_scenario_explanation(scenario: str) -> str:
    """Senaryo açıklaması"""
    explanations = {
        "normal": "Tüm kriterler dengeli bir şekilde değerlendirilmiştir.",
        "risk_onemsiz": "Risk faktörü düşük öneme sahip kabul edilmiştir.",
        "getiri_odakli": "Getiri maksimizasyonu önceliklendirilmiştir.",
        "guvenli": "Risk minimizasyonu ve güvenlik önceliklendirilmiştir."
    }
    return explanations.get(scenario, "")

@app.get("/session-status/{session_id}")
def get_session_status(session_id: str):
    """Oturum durumunu getir"""
    if session_id not in sessions:
        raise HTTPException(status_code=404, detail="Oturum bulunamadı")
    
    session = sessions[session_id]
    
    return {
        "session_id": session_id,
        "status": {
            "preferences_set": session["preferences"] is not None,
            "ahp_completed": session["ahp_weights"] is not None,
            "topsis_completed": session["topsis_results"] is not None,
            "scenarios_analyzed": session["scenario_analysis"] is not None
        },
        "created_at": session["created_at"]
    }

@app.get("/export-results/{session_id}")
def export_results(session_id: str):
    """Sonuçları JSON formatında dışa aktar"""
    if session_id not in sessions:
        raise HTTPException(status_code=404, detail="Oturum bulunamadı")
    
    session = sessions[session_id]
    
    export_data = {
        "session_id": session_id,
        "exported_at": datetime.now().isoformat(),
        "preferences": session.get("preferences"),
        "ahp_weights": session.get("ahp_weights"),
        "topsis_results": session.get("topsis_results"),
        "scenario_analysis": session.get("scenario_analysis"),
        "recommendation": None
    }
    
    # Öneri varsa ekle
    if session.get("topsis_results"):
        try:
            recommendation = get_recommendation(session_id)
            export_data["recommendation"] = recommendation
        except:
            pass
    
    return export_data

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8000))
    uvicorn.run(app, host="0.0.0.0", port=port)