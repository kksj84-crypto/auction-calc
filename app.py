import re
import streamlit as st
from datetime import datetime

# ---------------------------------------------------------
# 1. 페이지 설정 및 고대비 다크모드 CSS
# ---------------------------------------------------------
st.set_page_config(
    page_title="경매 투자 안전마진 계산기",
    page_icon="🏠",
    layout="centered",
    initial_sidebar_state="collapsed",
)

st.markdown("""
<style>
    .stApp { background-color: #0b101b !important; color: #f1f5f9 !important; }
    .block-container {
        padding-top: 4.2rem !important;
        padding-bottom: 3rem !important;
        max-width: 760px;
    }

    /* 모든 위젯 라벨·설명·목록·라디오·체크박스 글자색 강제 밝게 고정 */
    label, .stMarkdown p, .stMarkdown li, .stCaption, [data-testid="stWidgetLabel"] p {
        color: #e2e8f0 !important;
        font-weight: 500 !important;
    }
    [data-testid="stWidgetLabel"] p {
        font-weight: 600 !important;
    }
    div[role="radiogroup"] label p,
    [data-testid="stCheckbox"] label p {
        color: #f8fafc !important;
        font-weight: 500 !important;
    }

    /* 입력칸(텍스트·숫자·특이사항) 내부 글자색 및 커서 진한 검정 고정 */
    input, textarea {
        color: #0f172a !important;
        -webkit-text-fill-color: #0f172a !important;
        caret-color: #0f172a !important;
        background-color: #ffffff !important;
    }
    input::placeholder, textarea::placeholder {
        color: #64748b !important;
        -webkit-text-fill-color: #64748b !important;
    }

    /* 'Press Ctrl+Enter to apply' 영어 안내 문구 숨김 */
    [data-testid="InputInstructions"] {
        display: none !important;
    }

    /* 버튼 스타일 시인성 강화 */
    div.stButton > button {
        background-color: #2563eb !important;
        color: #ffffff !important;
        border: 1px solid #60a5fa !important;
        border-radius: 10px !important;
        font-weight: 700 !important;
        padding: 0.45rem 1rem !important;
    }
    div.stButton > button p {
        color: #ffffff !important;
    }

    /* 탭 메뉴: 표준 role="tab" 직접 지정으로 비선택 탭도 또렷하게 고정 */
    div[role="tablist"] {
        gap: 6px !important;
        border-bottom: none !important;
        margin-bottom: 10px !important;
    }
    button[role="tab"] {
        background-color: #162033 !important;
        border: 1px solid #334155 !important;
        border-radius: 10px !important;
        padding: 8px 14px !important;
        color: #f1f5f9 !important;
        opacity: 1 !important;
    }
    button[role="tab"] p,
    button[role="tab"] span,
    button[role="tab"] div {
        color: #f1f5f9 !important;
        opacity: 1 !important;
        font-weight: 700 !important;
    }
    button[role="tab"][aria-selected="true"] {
        background-color: #2563eb !important;
        border-color: #60a5fa !important;
        color: #ffffff !important;
    }
    button[role="tab"][aria-selected="true"] p,
    button[role="tab"][aria-selected="true"] span,
    button[role="tab"][aria-selected="true"] div {
        color: #ffffff !important;
    }
    div[data-baseweb="tab-highlight"],
    div[data-baseweb="tab-border"] {
        display: none !important;
    }

    /* 펼치기(Expander) 배경 및 헤더 시인성 고정 */
    [data-testid="stExpander"] {
        background-color: #131b2b !important;
        border: 1px solid #263550 !important;
        border-radius: 12px !important;
        margin-bottom: 12px !important;
    }
    [data-testid="stExpander"] summary, [data-testid="stExpander"] summary p {
        background-color: #182235 !important;
        color: #f8fafc !important;
        border-radius: 10px !important;
        font-weight: 700 !important;
    }

    /* 위험 경고 배너 */
    .risk-banner {
        background-color: rgba(239, 68, 68, 0.18);
        border: 1px solid rgba(239, 68, 68, 0.65);
        border-radius: 12px;
        padding: 12px 14px;
        margin-bottom: 12px;
        color: #fecaca;
        font-size: 13.5px;
    }

    /* 경매 회차 요약 바 */
    .auction-bar {
        background-color: #131b2b;
        border: 1px solid #2b3b57;
        border-radius: 12px;
        padding: 12px 14px;
        margin: 8px 0 14px 0;
        display: grid;
        grid-template-columns: repeat(2, 1fr);
        gap: 10px;
    }

    /* 카드 및 결과 박스 */
    .hero-box {
        border-radius: 14px;
        padding: 16px 16px;
        margin-bottom: 14px;
        border: 1px solid #2a3b59;
    }
    .hero-green { background: rgba(16, 185, 129, 0.14); border-color: rgba(16, 185, 129, 0.5); }
    .hero-yellow { background: rgba(245, 158, 11, 0.14); border-color: rgba(245, 158, 11, 0.5); }
    .hero-red { background: rgba(239, 68, 68, 0.14); border-color: rgba(239, 68, 68, 0.5); }

    .grid-2 {
        display: grid;
        grid-template-columns: repeat(2, 1fr);
        gap: 10px;
        margin-top: 12px;
    }
    .sub-card {
        background-color: #182235;
        border: 1px solid #263550;
        border-radius: 10px;
        padding: 12px 12px;
    }
    .muted { color: #cbd5e1; font-size: 12px; }
    .hint-won { color: #60a5fa; font-size: 12px; font-weight: 600; margin-top: -10px; margin-bottom: 10px; }
    .hint-ref { color: #93c5fd; font-size: 11.5px; margin-top: -6px; margin-bottom: 10px; }

    .val-xl {
        font-size: clamp(17px, 4.6vw, 23px);
        font-weight: 800;
        letter-spacing: -0.5px;
        margin-top: 3px;
        white-space: nowrap;
    }
    .val-lg {
        font-size: clamp(16px, 4.2vw, 20px);
        font-weight: 700;
        margin-top: 3px;
        white-space: nowrap;
    }
    .cost-row {
        display: flex;
        justify-content: space-between;
        padding: 7px 0;
        border-bottom: 1px solid #24324a;
        font-size: 13.5px;
        color: #f1f5f9;
    }
    .cost-row:last-child { border-bottom: none; }

    /* 사용법 박스 스타일 */
    .guide-box {
        font-size: 13.5px;
        line-height: 1.65;
        color: #e2e8f0;
    }
    .guide-box b { color: #93c5fd; }
    .guide-warn {
        margin-top: 10px;
        padding: 10px 12px;
        background-color: rgba(245, 158, 11, 0.12);
        border: 1px solid rgba(245, 158, 11, 0.4);
        border-radius: 8px;
        color: #fde68a;
        font-size: 12.5px;
    }
</style>
""", unsafe_allow_html=True)

# ---------------------------------------------------------
# 2. 초기 상태값(Session State) 세팅
# ---------------------------------------------------------
FAIL_OPTIONS = [
    "신건 (1차 · 0유찰)",
    "1유찰 (2차)",
    "2유찰 (3차)",
    "3유찰 (4차)",
    "4유찰 (5차)",
    "5유찰 (6차)",
    "6유찰 (7차)",
    "7유찰 (8차)",
    "8유찰 (9차)",
    "9유찰 (10차)",
    "10유찰 (11차)",
]

defaults = {
    "appraisal": 60000,
    "sell_price": 59000,
    "recent_trade_ref": "",
    "target_profit": 3000,
    "hold_months": 6,
    "region_opt": "서울 (20%)",
    "deposit_opt": "일반 (10%)",
    "fail_opt": "1유찰 (2차)",
    "m_case": "",
    "m_price": "",
    "m_fee": "",
    "risk_warnings": [],
    "parse_notice": "",
}
for k, v in defaults.items():
    if k not in st.session_state:
        st.session_state[k] = v


# ---------------------------------------------------------
# 3. 공통 포맷·계산·경매 사이트 텍스트 파싱 함수
# ---------------------------------------------------------
def fmt_krw(manwon: float) -> str:
    sign = "-" if manwon < 0 else ""
    val = abs(round(manwon))
    eok = val // 10000
    rem = val % 10000
    if eok > 0 and rem > 0:
        return f"{sign}{eok}억 {rem:,}만 원"
    elif eok > 0:
        return f"{sign}{eok}억 원"
    else:
        return f"{sign}{rem:,}만 원"


def fmt_won(manwon: float) -> str:
    return f"{int(round(manwon * 10000)):,}원"


def calc_brokerage_fee(sell_price_manwon: float) -> float:
    if sell_price_manwon < 20000:
        rate = 0.005
    elif sell_price_manwon < 90000:
        rate = 0.004
    elif sell_price_manwon < 120000:
        rate = 0.005
    elif sell_price_manwon < 150000:
        rate = 0.006
    else:
        rate = 0.007
    return sell_price_manwon * rate


def parse_auction_text(raw: str) -> dict:
    res = {
        "m_case": "",
        "m_price": "",
        "m_fee": "",
        "recent_trade_ref": "",
        "risk_warnings": [],
    }

    # 1) 사건번호
    m_case_no = re.search(r'([가-힣]+\d+계\s*\d{4}-\d+|\d{4}타경\d+)', raw)
    case_no = m_case_no.group(1).strip() if m_case_no else ""

    # 2) 소재지 주소
    m_addr = re.search(r'\[목록\d+\]\s*(?:\d{5}\s*)?([^\[\n]+?)(?:\s*\[|\s*지도|\n)', raw)
    addr = m_addr.group(1).strip() if m_addr else ""
    if case_no or addr:
        res["m_case"] = " · ".join([x for x in [case_no, addr] if x])

    # 3) 지역 (서울 20% / 경기·기타 30%)
    area_check = addr if addr else raw[:400]
    res["region_opt"] = "서울 (20%)" if "서울" in area_check else "경기·기타 (30%)"

    # 4) 최초 감정가 (원 -> 만 원)
    m_app = re.search(r'감\s*-?\s*정\s*-?\s*가[\s\S]{0,20}?([\d,]{7,})', raw)
    if not m_app:
        m_app = re.search(r'감정평가\s*합계\s*([\d,]{7,})', raw)
    if m_app:
        app_won = int(m_app.group(1).replace(",", ""))
        app_man = max(1000, min(5000000, round(app_won / 10000)))
        res["appraisal"] = app_man

    # 5) 현재 진행 회차 (기일내역의 '진행' 행 기준 · 1차~11차 지원)
    m_round = re.search(r'(\d+)차\s*\d{4}\.\d{2}\.\d{2}\s*진행', raw)
    if m_round:
        rnd = int(m_round.group(1))
        fail_idx = max(0, min(len(FAIL_OPTIONS) - 1, rnd - 1))
        res["fail_opt"] = FAIL_OPTIONS[fail_idx]

    # 6) 입찰보증금 (10% vs 20%)
    if re.search(r'입\s*-?\s*찰\s*-?\s*보\s*-?\s*증\s*-?\s*금[\s\S]{0,20}?\(20%\)', raw):
        res["deposit_opt"] = "재경매 (20%)"
    else:
        res["deposit_opt"] = "일반 (10%)"

    # 7) 미납 관리비 (0원일 때 '없음')
    m_fee = re.search(r'체납액\s*:\s*([\d,]+)', raw)
    if m_fee:
        fee_won = int(m_fee.group(1).replace(",", ""))
        if fee_won == 0:
            res["m_fee"] = "없음"
        else:
            m_mon = re.search(r'(\d+개월)', raw[m_fee.start():m_fee.start() + 80])
            mon_txt = f" ({m_mon.group(1)})" if m_mon else ""
            res["m_fee"] = f"약 {round(fee_won / 10000):,}만 원{mon_txt}"

    # 8) 본건 전용면적 추출 후 동일 평형(±2㎡) 최신 매매 1건 추출 -> -5% 보수적 매도가 자동 적용
    target_area = None
    m_area = re.search(r'전용면적\s*([\d.]+)\s*㎡', raw)
    if not m_area:
        m_area = re.search(r'건\s*-?\s*물\s*-?\s*면\s*-?\s*적[\s\S]{0,15}?([\d.]+)\s*㎡', raw)
    if m_area:
        target_area = float(m_area.group(1))

    trades = re.findall(r'매매\s*(\d{4}\.\d{2}\.\d{2})[^\n]*?([\d.]+)\s*㎡[^\n]*?([\d,]{8,})', raw)
    matched_trade = None
    for t_date, t_area_str, t_price_str in trades:
        t_area = float(t_area_str)
        if target_area is None or abs(t_area - target_area) <= 2.0:
            matched_trade = (t_date, t_area, round(int(t_price_str.replace(",", "")) / 10000))
            break

    if matched_trade:
        t_date, t_area, t_man = matched_trade
        conservative_man = max(1000, min(5000000, round(t_man * 0.95, -2)))
        res["m_price"] = f"최근 매매 {fmt_krw(t_man)} ({t_area}㎡ · {t_date})"
        res["recent_trade_ref"] = f"📌 최근 실거래 {fmt_krw(t_man)} ({t_area}㎡)에서 -5% 보수적 자동 반영"
        res["sell_price"] = int(conservative_man)
    else:
        res["m_price"] = ""
        res["recent_trade_ref"] = ""
        if "appraisal" in res:
            res["sell_price"] = res["appraisal"]

    # 9) 핵심 위험 키워드 정밀 감지
    warnings = []
    if "인수조건변경" in raw:
        warnings.append("HUG 인수조건변경 (확약서 재확인 필요)")
    if "선순위임차인" in raw:
        warnings.append("선순위 임차인 존재")
    if "소멸되지" in raw:
        warnings.append("매각으로 소멸되지 않는 권리 있음")

    # '인수액' 뒤에 실제 0보다 큰 숫자가 있을 때만 경고 ('인수액 없음' 무시)
    insu_nums = re.findall(r'인수액\s*([\d,]+)', raw)
    if any(int(n.replace(",", "")) > 0 for n in insu_nums):
        warnings.append("낙찰자 인수 금액 발생")

    for kw, msg in [
        ("유치권", "유치권 신고/언급"),
        ("법정지상권", "법정지상권 이슈"),
        ("위반건축물", "위반건축물 등재"),
    ]:
        if kw in raw:
            warnings.append(msg)

    res["risk_warnings"] = warnings
    return res


# ---------------------------------------------------------
# 4. 헤더 및 선택형 유료 경매 사이트 자동 입력 바
# ---------------------------------------------------------
st.markdown("<div style='font-size:24px; font-weight:800; color:#ffffff; margin-bottom:4px;'>🏠 경매 투자 안전마진 계산기</div>", unsafe_allow_html=True)
st.markdown("<div style='color:#cbd5e1; font-size:13px; margin-bottom:12px;'>현장 10초 판정 · 입력은 '만 원' 단위 (원 단위 자동 표시) · 세후 안전마진 기준</div>", unsafe_allow_html=True)

with st.expander("📋 유료 경매 사이트 정보 붙여넣기 (선택 · 자동 입력)", expanded=False):
    raw_text = st.text_area(
        "유료 경매 사이트 사건 페이지를 복사해 붙여넣으세요 (급할 땐 닫아두고 직접 입력)",
        height=120,
        placeholder="경매 사이트 사건 내용을 복사 → 여기 붙여넣기 → 아래 [자동 채우기] 클릭",
    )
    if st.button("⚡ 자동 채우기", use_container_width=True):
        if raw_text.strip():
            parsed = parse_auction_text(raw_text)
            for k, v in parsed.items():
                st.session_state[k] = v
            st.session_state["parse_notice"] = "✅ 경매 사이트 정보가 자동 입력되었습니다. (보수적 매도가 -5% 자동 반영)"
            st.rerun()
        else:
            st.warning("붙여넣은 내용이 없습니다.")

if st.session_state.get("parse_notice"):
    st.success(st.session_state["parse_notice"])

tab1, tab2, tab3 = st.tabs(["💰 안전마진", "🏢 임대 수익", "📝 임장 메모"])

# =========================================================
# TAB 1: 경매 안전마진 계산기
# =========================================================
with tab1:
    if st.session_state.get("risk_warnings"):
        warn_items = " · ".join(st.session_state["risk_warnings"])
        st.markdown(
            f"<div class='risk-banner'><b>⚠️ 권리분석 주의 키워드 감지</b><br>{warn_items}</div>",
            unsafe_allow_html=True,
        )

    c1, c2 = st.columns(2)
    with c1:
        appraisal = st.number_input("최초 감정가 (만 원)", min_value=1000, max_value=5000000, step=1000, key="appraisal")
        st.markdown(f"<div class='hint-won'>→ {fmt_won(appraisal)} ({fmt_krw(appraisal)})</div>", unsafe_allow_html=True)

        sell_price = st.number_input("보수적 예상 매도가 (만 원)", min_value=1000, max_value=5000000, step=500, key="sell_price")
        st.markdown(f"<div class='hint-won'>→ {fmt_won(sell_price)} ({fmt_krw(sell_price)})</div>", unsafe_allow_html=True)
        if st.session_state.get("recent_trade_ref"):
            st.markdown(f"<div class='hint-ref'>{st.session_state['recent_trade_ref']}</div>", unsafe_allow_html=True)

    with c2:
        target_profit = st.number_input("목표 세후 순수익 (만 원)", min_value=0, max_value=1000000, step=500, key="target_profit")
        st.markdown(f"<div class='hint-won'>→ {fmt_won(target_profit)} ({fmt_krw(target_profit)})</div>", unsafe_allow_html=True)

        hold_months = st.number_input("예상 보유기간 (개월)", min_value=1, max_value=36, step=1, key="hold_months")

    a1, a2 = st.columns(2)
    with a1:
        region_opt = st.radio("지역 (유찰 저감률)", ["서울 (20%)", "경기·기타 (30%)"], horizontal=True, key="region_opt")
        drop_rate = 0.20 if "서울" in region_opt else 0.30
    with a2:
        deposit_opt = st.radio("입찰보증금", ["일반 (10%)", "재경매 (20%)"], horizontal=True, key="deposit_opt")
        deposit_rate = 0.10 if "일반" in deposit_opt else 0.20

    fail_opt = st.selectbox("현재 경매 회차 (신건 ~ 10유찰)", FAIL_OPTIONS, key="fail_opt")
    fail_cnt = FAIL_OPTIONS.index(fail_opt)

    min_sale_price = appraisal * ((1.0 - drop_rate) ** fail_cnt)
    min_sale_pct = ((1.0 - drop_rate) ** fail_cnt) * 100
    bid_deposit = min_sale_price * deposit_rate

    st.markdown(f"""
    <div class="auction-bar">
        <div>
            <div class="muted">현재 회차 최저매각가격 ({min_sale_pct:.1f}%)</div>
            <div class="val-lg" style="color:#fbbf24;">{fmt_krw(min_sale_price)}</div>
            <div class="muted">{fmt_won(min_sale_price)}</div>
        </div>
        <div>
            <div class="muted">입찰보증금 ({int(deposit_rate*100)}%, 최저가 기준)</div>
            <div class="val-lg" style="color:#38bdf8;">{fmt_krw(bid_deposit)}</div>
            <div class="muted">{fmt_won(bid_deposit)}</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    min_bid = max(100, int(round(min_sale_price)))
    max_bid = max(int(appraisal * 1.15), min_bid + 5000)
    default_bid = min(max_bid, max(min_bid, int(round(min_sale_price * 1.05, -2))))

    bid_price = st.slider(
        "예상 낙찰가 조절 (만 원 · 최저매각가격 이상)",
        min_value=min_bid,
        max_value=max_bid,
        value=default_bid,
        step=100,
    )
    bid_ratio = (bid_price / appraisal) * 100 if appraisal else 0.0
    st.markdown(
        f"<div style='color:#f8fafc; font-size:13.5px; margin-bottom:10px;'>현재 설정 낙찰가: "
        f"<b style='color:#60a5fa;'>{fmt_krw(bid_price)}</b> ({fmt_won(bid_price)} · 감정가 대비 <b>{bid_ratio:.1f}%</b>)</div>",
        unsafe_allow_html=True,
    )

    c3, c4 = st.columns(2)
    with c3:
        loan_ratio = st.slider("대출 비율 (%)", min_value=0, max_value=85, value=70, step=5)
    with c4:
        loan_rate = st.number_input("예상 대출금리 (%)", min_value=1.0, max_value=12.0, value=4.8, step=0.1)

    c5, c6 = st.columns(2)
    with c5:
        repair_preset = st.radio(
            "명도·수리비 수준",
            ["기본 (700만)", "중간 (1,500만)", "보수적 (2,500만)"],
            horizontal=True,
        )
        repair_map = {"기본 (700만)": 700, "중간 (1,500만)": 1500, "보수적 (2,500만)": 2500}
        repair_cost = repair_map[repair_preset]
    with c6:
        acq_option = st.radio(
            "취득세율 (간이)",
            ["1.1% (일반 주택)", "4.6% (오피스텔·상가·중과)"],
            horizontal=True,
        )
        acq_rate = 0.011 if "1.1%" in acq_option else 0.046

    tax_option = st.radio(
        "예상 세율 (양도세·종소세 간이 적용)",
        ["세전 (0%)", "20%", "30%", "40%"],
        index=1,
        horizontal=True,
    )
    tax_map = {"세전 (0%)": 0.0, "20%": 0.20, "30%": 0.30, "40%": 0.40}
    tax_rate = tax_map[tax_option]
    tax_label = "세전" if tax_rate == 0 else f"세후 · {int(tax_rate*100)}%"

    etc_fixed_cost = 150.0
    acq_cost = bid_price * acq_rate
    loan_amount = bid_price * (loan_ratio / 100.0)
    interest_cost = loan_amount * (loan_rate / 100.0) * (hold_months / 12.0)
    brokerage_cost = calc_brokerage_fee(sell_price)
    total_extra_cost = acq_cost + interest_cost + brokerage_cost + repair_cost + etc_fixed_cost

    pre_tax_profit = sell_price - bid_price - total_extra_cost
    tax_cost = pre_tax_profit * tax_rate if pre_tax_profit > 0 else 0.0
    net_profit = pre_tax_profit - tax_cost

    my_cash = (bid_price - loan_amount) + acq_cost + repair_cost + etc_fixed_cost
    roi = (net_profit / my_cash * 100) if my_cash > 0 else 0.0
    safety_margin_pct = (net_profit / sell_price * 100) if sell_price > 0 else 0.0

    pre_tax_target = (target_profit / (1.0 - tax_rate)) if (target_profit > 0 and tax_rate < 1.0) else target_profit
    cost_factor = 1.0 + acq_rate + (loan_ratio / 100.0) * (loan_rate / 100.0) * (hold_months / 12.0)
    max_bid_limit = (sell_price - brokerage_cost - repair_cost - etc_fixed_cost - pre_tax_target) / cost_factor

    if max_bid_limit < min_sale_price:
        sig_class, sig_title, sig_color = "hero-red", "🔴 손실 위험 · 입찰 포기 (유찰 대기)", "#f87171"
        sig_desc = f"최저가({fmt_krw(min_sale_price)})가 적정 상한가보다 비쌉니다. 다음 유찰을 기다리세요."
    elif bid_price <= max_bid_limit and net_profit >= target_profit:
        sig_class, sig_title, sig_color = "hero-green", "🟢 안전마진 충분 · 입찰 검토", "#34d399"
        sig_desc = f"입찰 상한가 대비 {fmt_krw(max_bid_limit - bid_price)} 여유 · 안전마진율 {safety_margin_pct:.1f}%"
    elif net_profit > 0:
        sig_class, sig_title, sig_color = "hero-yellow", "🟡 수익성 부족 · 가격 조정 필요", "#fbbf24"
        sig_desc = f"목표 수익({fmt_krw(target_profit)})에 못 미칩니다. 입찰가를 {fmt_krw(max_bid_limit)} 이하로 낮추세요."
    else:
        sig_class, sig_title, sig_color = "hero-red", "🔴 손실 위험 · 입찰 포기", "#f87171"
        sig_desc = f"보수적 매도가 기준 손실 구간입니다. 상한가보다 {fmt_krw(bid_price - max_bid_limit)} 비쌉니다."

    st.markdown(f"""
    <div class="hero-box {sig_class}">
        <div style="font-size:20px; font-weight:800; color:{sig_color};">{sig_title}</div>
        <div style="margin-top:4px; color:#f1f5f9; font-size:13.5px;">{sig_desc}</div>
        <div class="grid-2">
            <div class="sub-card">
                <div class="muted">예상 순수익 ({tax_label})</div>
                <div class="val-xl" style="color:{'#34d399' if net_profit > 0 else '#f87171'};">{fmt_krw(net_profit)}</div>
                <div class="muted">안전마진율 {safety_margin_pct:.1f}% (매도가 대비)</div>
            </div>
            <div class="sub-card">
                <div class="muted">적정 입찰 상한가</div>
                <div class="val-xl" style="color:#60a5fa;">{fmt_krw(max_bid_limit)}</div>
                <div class="muted">감정가 대비 {(max_bid_limit / appraisal * 100):.1f}%</div>
            </div>
            <div class="sub-card">
                <div class="muted">내 현금 투자금</div>
                <div class="val-lg" style="color:#f8fafc;">{fmt_krw(my_cash)}</div>
                <div class="muted">대출 {fmt_krw(loan_amount)}</div>
            </div>
            <div class="sub-card">
                <div class="muted">실투자금 수익률 (ROI)</div>
                <div class="val-lg" style="color:{'#34d399' if roi > 0 else '#f87171'};">{roi:.1f}%</div>
                <div class="muted">보유 {hold_months}개월 · {tax_label}</div>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    with st.expander("🧾 세부 부대비용 및 세금 내역 보기", expanded=False):
        st.markdown(f"""
        <div class="cost-row"><span>취득 관련 비용 ({acq_rate*100:.1f}%)</span><b>{fmt_won(acq_cost)}</b></div>
        <div class="cost-row"><span>대출이자 ({hold_months}개월, 연 {loan_rate:.1f}%)</span><b>{fmt_won(interest_cost)}</b></div>
        <div class="cost-row"><span>매도 중개수수료 (추정)</span><b>{fmt_won(brokerage_cost)}</b></div>
        <div class="cost-row"><span>명도·수리비 ({repair_preset.split()[0]})</span><b>{fmt_won(repair_cost)}</b></div>
        <div class="cost-row"><span>기타 부대비용 (법무·등기 등)</span><b>{fmt_won(etc_fixed_cost)}</b></div>
        <div class="cost-row"><span>예상 세금 ({tax_option})</span><b>{fmt_won(tax_cost)}</b></div>
        <div class="cost-row" style="color:#fbbf24;"><span><b>총 비용·세금 합계</b></span><b>{fmt_won(total_extra_cost + tax_cost)}</b></div>
        """, unsafe_allow_html=True)

    st.session_state["calc_summary"] = (
        f"- 감정가: {fmt_krw(appraisal)} / 최저가({fail_opt}, {min_sale_pct:.1f}%): {fmt_krw(min_sale_price)}\n"
        f"- 보수적 예상 매도가: {fmt_krw(sell_price)} / 입찰보증금({int(deposit_rate*100)}%): {fmt_krw(bid_deposit)}\n"
        f"- 적정 입찰 상한가(목표 {fmt_krw(target_profit)}, {tax_label}): {fmt_krw(max_bid_limit)} ({max_bid_limit/appraisal*100:.1f}%)\n"
        f"- 시뮬레이션 낙찰가: {fmt_krw(bid_price)} → 순수익 {fmt_krw(net_profit)} (안전마진율 {safety_margin_pct:.1f}%, ROI {roi:.1f}%)\n"
        f"- 판정: {sig_title}"
    )


# =========================================================
# TAB 2: 임대 수익 계산기 (월세 · 1번 탭 연동 지원)
# =========================================================
with tab2:
    sync_tab1 = st.checkbox("🔗 1번 탭(안전마진) 낙찰가·대출·수리비 그대로 가져오기", value=True)

    r1, r2 = st.columns(2)
    with r1:
        if sync_tab1:
            r_bid = bid_price
            st.markdown(
                f"<div class='sub-card' style='margin-bottom:12px;'>"
                f"<div class='muted'>연동된 예상 낙찰가</div>"
                f"<div class='val-lg' style='color:#60a5fa;'>{fmt_krw(r_bid)}</div>"
                f"<div class='muted'>{fmt_won(r_bid)}</div></div>",
                unsafe_allow_html=True,
            )
        else:
            r_bid = st.number_input("예상 낙찰가 (만 원)", min_value=1000, max_value=5000000, value=10000, step=500, key="r_bid")
            st.markdown(f"<div class='hint-won'>→ {fmt_won(r_bid)} ({fmt_krw(r_bid)})</div>", unsafe_allow_html=True)

        r_deposit = st.number_input("임대 보증금 (만 원)", min_value=0, max_value=1000000, value=3000, step=100)
        st.markdown(f"<div class='hint-won'>→ {fmt_won(r_deposit)}</div>", unsafe_allow_html=True)

        r_monthly = st.number_input("예상 월세 (만 원)", min_value=0, max_value=10000, value=150, step=5)
        st.markdown(f"<div class='hint-won'>→ {fmt_won(r_monthly)}</div>", unsafe_allow_html=True)

    with r2:
        if sync_tab1:
            r_loan_ratio = loan_ratio
            r_loan_rate = loan_rate
            r_acq_rate = acq_rate * 100.0
            r_repair = repair_cost
            st.markdown(
                f"<div class='sub-card' style='margin-bottom:12px;'>"
                f"<div class='muted'>연동된 대출·취득세·수리비 조건</div>"
                f"<div style='font-size:14.5px; font-weight:700; color:#f8fafc; margin-top:4px;'>"
                f"대출 {r_loan_ratio}% · 금리 {r_loan_rate:.1f}% · 취득세 {r_acq_rate:.1f}%</div>"
                f"<div class='muted' style='margin-top:4px;'>명도·수리비 {fmt_krw(r_repair)} + 부대비 150만 원 포함</div></div>",
                unsafe_allow_html=True,
            )
        else:
            r_loan_ratio = st.slider("대출 비율 (%)", min_value=0, max_value=85, value=70, step=5, key="r_loan")
            r_loan_rate = st.number_input("대출금리 (%)", min_value=1.0, max_value=12.0, value=4.8, step=0.1, key="r_rate")
            r_acq_rate = st.selectbox("취득·부대비용률 (%)", [4.6, 1.1, 5.0], index=0)
            r_repair = st.number_input("명도·수리비 (만 원)", min_value=0, max_value=100000, value=700, step=100, key="r_repair")
            st.markdown(f"<div class='hint-won'>→ {fmt_won(r_repair)}</div>", unsafe_allow_html=True)

    r_loan_amt = r_bid * (r_loan_ratio / 100.0)
    r_acq_cost = r_bid * (r_acq_rate / 100.0) + 150.0
    r_my_cash = (r_bid + r_acq_cost + r_repair) - r_loan_amt - r_deposit
    r_monthly_int = (r_loan_amt * (r_loan_rate / 100.0)) / 12.0
    r_net_monthly = r_monthly - r_monthly_int
    r_annual_yield = ((r_net_monthly * 12) / r_my_cash * 100) if r_my_cash > 0 else 0.0

    if r_annual_yield >= 7.0 and r_net_monthly > 0:
        r_cls, r_sig, r_col = "hero-green", "🟢 월세 수익성 양호", "#34d399"
    elif r_annual_yield >= 4.0 and r_net_monthly > 0:
        r_cls, r_sig, r_col = "hero-yellow", "🟡 보통 (보유·시세차익 병행 검토)", "#fbbf24"
    else:
        r_cls, r_sig, r_col = "hero-red", "🔴 임대 수익성 부족", "#f87171"

    st.markdown(f"""
    <div class="hero-box {r_cls}">
        <div style="font-size:19px; font-weight:800; color:{r_col};">{r_sig}</div>
        <div class="grid-2">
            <div class="sub-card">
                <div class="muted">연간 투자수익률 (세전)</div>
                <div class="val-xl" style="color:{r_col};">{r_annual_yield:.2f}%</div>
                <div class="muted">연 순수익 {fmt_won(r_net_monthly * 12)}</div>
            </div>
            <div class="sub-card">
                <div class="muted">월 순현금흐름</div>
                <div class="val-xl" style="color:{'#34d399' if r_net_monthly > 0 else '#f87171'};">{fmt_won(r_net_monthly)}</div>
                <div class="muted">월세 {r_monthly:,}만 - 이자 {r_monthly_int:.1f}만</div>
            </div>
            <div class="sub-card">
                <div class="muted">총 실투자금 (수리비 포함)</div>
                <div class="val-lg" style="color:#f8fafc;">{fmt_krw(r_my_cash)}</div>
                <div class="muted">{fmt_won(r_my_cash)}</div>
            </div>
            <div class="sub-card">
                <div class="muted">월 대출이자</div>
                <div class="val-lg" style="color:#f8fafc;">{fmt_won(r_monthly_int)}</div>
                <div class="muted">대출금 {fmt_krw(r_loan_amt)}</div>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)


# =========================================================
# TAB 3: 임장 메모 (원클릭 복사 지원)
# =========================================================
with tab3:
    m_case = st.text_input("물건 주소 및 사건번호", placeholder="예: 2026타경10589 · 서울 노원구 중계그린 122동 1503호", key="m_case")
    m_price = st.text_input("주변 급매 시세 (부동산 확인)", placeholder="예: 같은 평형 급매 7.1억 / 전세 4.0억", key="m_price")

    mc1, mc2 = st.columns(2)
    with mc1:
        m_leak = st.selectbox("누수 및 수리 필요 여부", ["양호 (도배·장판)", "부분 수리 필요", "올수리 필요", "누수·결로 의심", "확인 불가"])
        m_occ = st.selectbox("점유 상태", ["자가 점유", "임차인 점유", "공실", "확인 불가"])
    with mc2:
        m_park = st.selectbox("주차 여건", ["여유 (1.2대+)", "보통 (0.8~1.1대)", "부족 (0.7대 이하)", "이중주차 심함"])
        m_fee = st.text_input("미납 관리비 등", placeholder="예: 약 80만 원 / 없음", key="m_fee")

    m_note = st.text_area("현장 특이사항", placeholder="채광, 향, 소음, 인근 분위기, 점유자 태도 등 자유롭게 메모")

    calc_txt = st.session_state.get("calc_summary", "")
    warn_txt = ""
    if st.session_state.get("risk_warnings"):
        warn_txt = f"\n■ 권리 주의사항: {', '.join(st.session_state['risk_warnings'])}"

    memo_text = f"""[경매 임장 기록 · {datetime.now().strftime('%Y-%m-%d')}]
■ 물건/사건번호: {m_case or '-'}
■ 주변 급매 시세: {m_price or '-'}
■ 누수/수리: {m_leak}
■ 점유 상태: {m_occ}
■ 주차 여건: {m_park}
■ 미납 관리비: {m_fee or '-'}{warn_txt}
■ 현장 특이사항: {m_note or '-'}

[안전마진 계산 요약]
{calc_txt}"""

    st.markdown("<div style='color:#f8fafc; font-weight:700; margin-top:8px;'>📋 아래 박스 오른쪽 위 복사 아이콘을 누르면 한 번에 복사됩니다.</div>", unsafe_allow_html=True)
    st.code(memo_text, language=None)

# ---------------------------------------------------------
# 5. 하단 사용법 및 주의사항 (접기/펼치기)
# ---------------------------------------------------------
st.markdown("<div style='margin-top:16px;'></div>", unsafe_allow_html=True)
with st.expander("📖 사용법 및 주의사항", expanded=False):
    st.markdown("""
    <div class="guide-box">
        <b>1. 입력 방법 (직접 입력 vs 자동 입력)</b><br>
        • 모든 금액은 <b>'만 원' 단위</b>로 입력합니다. (예: 6억 원 → 60000 / 100억 원 → 1000000)<br>
        • 맨 위 <b>[유료 경매 사이트 정보 붙여넣기]</b>를 사용하면 동일 평형 실거래가에서 <b>-5%를 낮춘 보수적 매도가</b>가 자동 반영됩니다.<br><br>
        <b>2. 세후 안전마진 & 3단계 판정</b><br>
        • 보수적 매도가에서 취득세·이자·수리비·중개비·예상 세금을 모두 뺀 <b>세후 순수익</b>으로 입찰 여부를 판정합니다.<br>
        • 🟢 안전마진 충분 · 🟡 가격 조정 필요 · 🔴 손실 위험(입찰 포기) 기준으로 객관적인 입찰 상한가를 지킬 수 있습니다.<br><br>
        <b>3. 임대 수익 연동 & 임장 메모 저장</b><br>
        • <b>[임대 수익]</b> 탭은 1번 탭의 낙찰가·대출·수리비가 자동 연동되며, <b>[임장 메모]</b> 탭 맨 아래 복사 아이콘으로 결과를 바로 보관할 수 있습니다.
        <div class="guide-warn">
            ⚠️ <b>참고용 안내:</b> 본 계산기는 현장 10초 판정용 간이 도구입니다. 실제 입찰 전에는 취득세 중과 여부, 실제 세율, 인수 권리(선순위 임차인 등)와 수리비를 반드시 별도로 확인하세요.
        </div>
    </div>
    """, unsafe_allow_html=True)
