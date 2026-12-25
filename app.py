import streamlit as st
from datetime import datetime

# ---------------------------------------------------------
# 1. 페이지 설정 및 고대비 다크모드 CSS
# ---------------------------------------------------------
st.set_page_config(
    page_title="경매 투자 계산기",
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

    /* 모든 위젯 라벨·설명·라디오·체크박스 글자색 강제 밝게 고정 */
    label, .stMarkdown p, .stCaption, [data-testid="stWidgetLabel"] p {
        color: #e2e8f0 !important;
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

    /* 탭 메뉴: 버튼형(알약) 스타일로 선택/비선택 모두 또렷하게 */
    div[data-testid="stTabs"] button[data-baseweb="tab"] {
        background-color: #162033 !important;
        border: 1px solid #334155 !important;
        border-radius: 10px !important;
        padding: 8px 12px !important;
        margin-right: 6px !important;
        color: #e2e8f0 !important;
        opacity: 1 !important;
    }
    div[data-testid="stTabs"] button[data-baseweb="tab"] * {
        color: #e2e8f0 !important;
        opacity: 1 !important;
        font-weight: 700 !important;
    }
    div[data-testid="stTabs"] button[data-baseweb="tab"][aria-selected="true"] {
        background-color: #2563eb !important;
        border-color: #60a5fa !important;
        color: #ffffff !important;
    }
    div[data-testid="stTabs"] button[data-baseweb="tab"][aria-selected="true"] * {
        color: #ffffff !important;
    }
    div[data-testid="stTabs"] [data-baseweb="tab-highlight"] {
        display: none !important;
    }

    /* 펼치기(Expander) 배경 및 헤더 시인성 고정 */
    [data-testid="stExpander"] {
        background-color: #131b2b !important;
        border: 1px solid #263550 !important;
        border-radius: 12px !important;
    }
    [data-testid="stExpander"] summary, [data-testid="stExpander"] summary p {
        background-color: #182235 !important;
        color: #f8fafc !important;
        border-radius: 10px !important;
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

    /* 모바일에서도 한 줄로 깔끔하게 나오도록 글자 크기 자동 조절 */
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
</style>
""", unsafe_allow_html=True)

# ---------------------------------------------------------
# 2. 공통 포맷 및 계산 함수
# ---------------------------------------------------------
def fmt_krw(manwon: float) -> str:
    """만 원 단위 -> 'O억 O,OOO만 원'"""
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
    """만 원 단위 -> '600,000,000원' (천 단위 콤마)"""
    return f"{int(round(manwon * 10000)):,}원"


def calc_brokerage_fee(sell_price_manwon: float) -> float:
    if sell_price_manwon < 20000:
        rate = 0.005
    elif sell_price_manwon < 90000:
        rate = 0.004
    elif sell_price_manwon < 120000:
        rate = 0.005
    else:
        rate = 0.006
    return sell_price_manwon * rate


# ---------------------------------------------------------
# 3. 헤더 및 3개 탭 구성
# ---------------------------------------------------------
st.markdown("<div style='font-size:24px; font-weight:800; color:#ffffff; margin-bottom:4px;'>🏠 경매 투자 계산기</div>", unsafe_allow_html=True)
st.markdown("<div style='color:#cbd5e1; font-size:13px; margin-bottom:14px;'>현장 10초 판정 · 입력은 '만 원' 단위 (원 단위 자동 표시) · 세전 기준</div>", unsafe_allow_html=True)

tab1, tab2, tab3 = st.tabs(["💰 경매 수익", "🏢 임대 수익", "📝 임장 메모"])

# =========================================================
# TAB 1: 경매 수익 계산기
# =========================================================
with tab1:
    c1, c2 = st.columns(2)
    with c1:
        appraisal = st.number_input("최초 감정가 (만 원)", min_value=1000, max_value=500000, value=60000, step=1000)
        st.markdown(f"<div class='hint-won'>→ {fmt_won(appraisal)} ({fmt_krw(appraisal)})</div>", unsafe_allow_html=True)

        sell_price = st.number_input("예상 급매 매도가 (만 원)", min_value=1000, max_value=500000, value=62000, step=500)
        st.markdown(f"<div class='hint-won'>→ {fmt_won(sell_price)} ({fmt_krw(sell_price)})</div>", unsafe_allow_html=True)

    with c2:
        target_profit = st.number_input("목표 순수익 (만 원)", min_value=0, max_value=100000, value=3000, step=500)
        st.markdown(f"<div class='hint-won'>→ {fmt_won(target_profit)} ({fmt_krw(target_profit)})</div>", unsafe_allow_html=True)

        hold_months = st.number_input("예상 보유기간 (개월)", min_value=1, max_value=36, value=6, step=1)

    # 유찰 저감률 & 입찰보증금 설정
    a1, a2 = st.columns(2)
    with a1:
        region_opt = st.radio("지역 (유찰 저감률)", ["서울 (20%)", "경기·기타 (30%)"], horizontal=True)
        drop_rate = 0.20 if "서울" in region_opt else 0.30
    with a2:
        deposit_opt = st.radio("입찰보증금", ["일반 (10%)", "재경매 (20%)"], horizontal=True)
        deposit_rate = 0.10 if "일반" in deposit_opt else 0.20

    fail_opt = st.radio("현재 경매 회차", ["신건 (100%)", "1유찰", "2유찰", "3유찰"], index=1, horizontal=True)
    fail_map = {"신건 (100%)": 0, "1유찰": 1, "2유찰": 2, "3유찰": 3}
    fail_cnt = fail_map[fail_opt]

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

    # 입찰가 슬라이더 (최저매각가격부터 시작)
    min_bid = max(1000, int(round(min_sale_price)))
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

    etc_fixed_cost = 150.0
    acq_cost = bid_price * acq_rate
    loan_amount = bid_price * (loan_ratio / 100.0)
    interest_cost = loan_amount * (loan_rate / 100.0) * (hold_months / 12.0)
    brokerage_cost = calc_brokerage_fee(sell_price)
    total_extra_cost = acq_cost + interest_cost + brokerage_cost + repair_cost + etc_fixed_cost

    net_profit = sell_price - bid_price - total_extra_cost
    my_cash = (bid_price - loan_amount) + acq_cost + repair_cost + etc_fixed_cost
    roi = (net_profit / my_cash * 100) if my_cash > 0 else 0.0

    cost_factor = 1.0 + acq_rate + (loan_ratio / 100.0) * (loan_rate / 100.0) * (hold_months / 12.0)
    max_bid_limit = (sell_price - brokerage_cost - repair_cost - etc_fixed_cost - target_profit) / cost_factor

    if max_bid_limit < min_sale_price:
        sig_class, sig_title, sig_color = "hero-red", "🔴 이번 회차 패스 (유찰 대기)", "#f87171"
        sig_desc = f"최저가({fmt_krw(min_sale_price)})가 적정 상한가보다 비쌉니다. 다음 유찰을 기다리세요."
    elif bid_price <= max_bid_limit and net_profit >= target_profit:
        sig_class, sig_title, sig_color = "hero-green", "🟢 입찰 검토 가능", "#34d399"
        sig_desc = f"입찰 상한가 대비 {fmt_krw(max_bid_limit - bid_price)} 여유가 있습니다."
    elif net_profit > 0 and bid_price <= max_bid_limit * 1.03:
        sig_class, sig_title, sig_color = "hero-yellow", "🟡 수익성 재검토 필요", "#fbbf24"
        sig_desc = f"목표 수익({fmt_krw(target_profit)})에 다소 못 미칩니다. 입찰가를 낮추세요."
    else:
        sig_class, sig_title, sig_color = "hero-red", "🔴 입찰 가격 초과 또는 수익성 부족", "#f87171"
        sig_desc = f"상한가보다 {fmt_krw(bid_price - max_bid_limit)} 비쌉니다. 추격 입찰 금지!"

    st.markdown(f"""
    <div class="hero-box {sig_class}">
        <div style="font-size:20px; font-weight:800; color:{sig_color};">{sig_title}</div>
        <div style="margin-top:4px; color:#f1f5f9; font-size:13.5px;">{sig_desc}</div>
        <div class="grid-2">
            <div class="sub-card">
                <div class="muted">예상 순수익 (세전)</div>
                <div class="val-xl" style="color:{'#34d399' if net_profit > 0 else '#f87171'};">{fmt_krw(net_profit)}</div>
                <div class="muted">{fmt_won(net_profit)}</div>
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
                <div class="muted">보유 {hold_months}개월 기준</div>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    with st.expander("🧾 세부 부대비용 내역 보기", expanded=False):
        st.markdown(f"""
        <div class="cost-row"><span>취득 관련 비용 ({acq_rate*100:.1f}%)</span><b>{fmt_won(acq_cost)}</b></div>
        <div class="cost-row"><span>대출이자 ({hold_months}개월, 연 {loan_rate:.1f}%)</span><b>{fmt_won(interest_cost)}</b></div>
        <div class="cost-row"><span>매도 중개수수료 (추정)</span><b>{fmt_won(brokerage_cost)}</b></div>
        <div class="cost-row"><span>명도·수리비 ({repair_preset.split()[0]})</span><b>{fmt_won(repair_cost)}</b></div>
        <div class="cost-row"><span>기타 부대비용 (법무·등기 등)</span><b>{fmt_won(etc_fixed_cost)}</b></div>
        <div class="cost-row" style="color:#fbbf24;"><span><b>총 부대비용 합계</b></span><b>{fmt_won(total_extra_cost)}</b></div>
        """, unsafe_allow_html=True)

    st.session_state["calc_summary"] = (
        f"- 감정가: {fmt_krw(appraisal)} / 최저가({fail_opt}, {min_sale_pct:.1f}%): {fmt_krw(min_sale_price)}\n"
        f"- 입찰보증금({int(deposit_rate*100)}%): {fmt_krw(bid_deposit)} ({fmt_won(bid_deposit)})\n"
        f"- 입찰 상한가(목표 {fmt_krw(target_profit)}): {fmt_krw(max_bid_limit)} ({max_bid_limit/appraisal*100:.1f}%)\n"
        f"- 시뮬레이션 낙찰가: {fmt_krw(bid_price)} → 예상 순수익 {fmt_krw(net_profit)} (ROI {roi:.1f}%)\n"
        f"- 판정: {sig_title}"
    )


# =========================================================
# TAB 2: 임대 수익 계산기 (월세 · 1번 탭 연동 지원)
# =========================================================
with tab2:
    sync_tab1 = st.checkbox("🔗 1번 탭(경매 수익) 낙찰가·대출 조건 그대로 가져오기", value=True)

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
            r_bid = st.number_input("예상 낙찰가 (만 원)", min_value=1000, max_value=500000, value=10000, step=500, key="r_bid")
            st.markdown(f"<div class='hint-won'>→ {fmt_won(r_bid)} ({fmt_krw(r_bid)})</div>", unsafe_allow_html=True)

        r_deposit = st.number_input("임대 보증금 (만 원)", min_value=0, max_value=100000, value=3000, step=100)
        st.markdown(f"<div class='hint-won'>→ {fmt_won(r_deposit)}</div>", unsafe_allow_html=True)

        r_monthly = st.number_input("예상 월세 (만 원)", min_value=0, max_value=2000, value=150, step=5)
        st.markdown(f"<div class='hint-won'>→ {fmt_won(r_monthly)}</div>", unsafe_allow_html=True)

    with r2:
        if sync_tab1:
            r_loan_ratio = loan_ratio
            r_loan_rate = loan_rate
            r_acq_rate = acq_rate * 100.0
            st.markdown(
                f"<div class='sub-card' style='margin-bottom:12px;'>"
                f"<div class='muted'>연동된 대출·취득세 조건</div>"
                f"<div style='font-size:15px; font-weight:700; color:#f8fafc; margin-top:4px;'>"
                f"대출 {r_loan_ratio}% · 금리 {r_loan_rate:.1f}% · 취득세 {r_acq_rate:.1f}%</div>"
                f"<div class='muted' style='margin-top:4px;'>체크 해제 시 별도 물건 직접 입력 가능</div></div>",
                unsafe_allow_html=True,
            )
        else:
            r_loan_ratio = st.slider("대출 비율 (%)", min_value=0, max_value=85, value=70, step=5, key="r_loan")
            r_loan_rate = st.number_input("대출금리 (%)", min_value=1.0, max_value=12.0, value=4.8, step=0.1, key="r_rate")
            r_acq_rate = st.selectbox("취득·부대비용률 (%)", [4.6, 1.1, 5.0], index=0)

    r_loan_amt = r_bid * (r_loan_ratio / 100.0)
    r_acq_cost = r_bid * (r_acq_rate / 100.0) + 100.0
    r_my_cash = (r_bid + r_acq_cost) - r_loan_amt - r_deposit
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
                <div class="muted">총 실투자금</div>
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
    m_case = st.text_input("물건 주소 및 사건번호", placeholder="예: 2026타경10589 · 서울 노원구 중계그린 122동 1503호")
    m_price = st.text_input("주변 급매 시세 (부동산 확인)", placeholder="예: 같은 평형 급매 7.1억 / 전세 4.0억")

    mc1, mc2 = st.columns(2)
    with mc1:
        m_leak = st.selectbox("누수 및 수리 필요 여부", ["양호 (도배·장판)", "부분 수리 필요", "올수리 필요", "누수·결로 의심", "확인 불가"])
        m_occ = st.selectbox("점유 상태", ["자가 점유", "임차인 점유", "공실", "확인 불가"])
    with mc2:
        m_park = st.selectbox("주차 여건", ["여유 (1.2대+)", "보통 (0.8~1.1대)", "부족 (0.7대 이하)", "이중주차 심함"])
        m_fee = st.text_input("미납 관리비 등", placeholder="예: 약 80만 원 / 없음")

    m_note = st.text_area("현장 특이사항", placeholder="채광, 향, 소음, 인근 분위기, 점유자 태도 등 자유롭게 메모")

    calc_txt = st.session_state.get("calc_summary", "")
    memo_text = f"""[경매 임장 기록 · {datetime.now().strftime('%Y-%m-%d')}]
■ 물건/사건번호: {m_case or '-'}
■ 주변 급매 시세: {m_price or '-'}
■ 누수/수리: {m_leak}
■ 점유 상태: {m_occ}
■ 주차 여건: {m_park}
■ 미납 관리비: {m_fee or '-'}
■ 현장 특이사항: {m_note or '-'}

[수익 계산 요약]
{calc_txt}"""

    st.markdown("<div style='color:#f8fafc; font-weight:700; margin-top:8px;'>📋 아래 박스 오른쪽 위 복사 아이콘을 누르면 한 번에 복사됩니다.</div>", unsafe_allow_html=True)
    st.code(memo_text, language=None)
