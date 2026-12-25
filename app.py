import streamlit as st
from datetime import datetime

# ---------------------------------------------------------
# 1. 페이지 설정 및 모바일 최적화 다크모드 CSS
# ---------------------------------------------------------
st.set_page_config(
    page_title="경매 투자 계산기",
    page_icon="🏠",
    layout="centered",
    initial_sidebar_state="collapsed",
)

st.markdown("""
<style>
    .stApp { background-color: #0b101b; color: #e6edf7; }
    .block-container { padding-top: 2.2rem; padding-bottom: 3rem; max-width: 760px; }
    .card {
        background-color: #131b2b;
        border: 1px solid #222f46;
        border-radius: 14px;
        padding: 16px 18px;
        margin-bottom: 14px;
    }
    .hero-box {
        border-radius: 14px;
        padding: 18px 20px;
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
        margin-top: 10px;
    }
    .sub-card {
        background-color: #182235;
        border: 1px solid #263550;
        border-radius: 10px;
        padding: 12px 14px;
    }
    .muted { color: #94a3b8; font-size: 12.5px; }
    .val-xl { font-size: 26px; font-weight: 800; letter-spacing: -0.5px; margin-top: 2px; }
    .val-lg { font-size: 19px; font-weight: 700; margin-top: 2px; }
    .cost-row {
        display: flex;
        justify-content: space-between;
        padding: 6px 0;
        border-bottom: 1px solid #1e293b;
        font-size: 13.5px;
    }
    .cost-row:last-child { border-bottom: none; }
</style>
""", unsafe_allow_html=True)

# ---------------------------------------------------------
# 2. 공통 포맷 및 계산 함수 (향후 API/DB 확장 대비 분리)
# ---------------------------------------------------------
def fmt_krw(manwon: float) -> str:
    """만 원 단위 숫자를 'O억 O,OOO만 원' 형식으로 변환"""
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


def calc_brokerage_fee(sell_price_manwon: float) -> float:
    """매도 시 중개수수료 추정 (주택 기준 간이 요율)"""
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
st.markdown("<div style='font-size:24px; font-weight:800; margin-bottom:6px;'>🏠 경매 투자 계산기</div>", unsafe_allow_html=True)
st.caption("현장 10초 판정 · 모든 금액 입력은 '만 원' 단위 (예: 5억 = 50000) · 세전 기준")

tab1, tab2, tab3 = st.tabs(["💰 경매 수익 계산기", "🏢 임대 수익 계산기", "📝 임장 메모"])

# =========================================================
# TAB 1: 경매 수익 계산기 (단기 매도 · 핵심)
# =========================================================
with tab1:
    c1, c2 = st.columns(2)
    with c1:
        appraisal = st.number_input("감정가 (만 원)", min_value=1000, max_value=500000, value=60000, step=1000)
        sell_price = st.number_input("예상 급매 매도가 (만 원)", min_value=1000, max_value=500000, value=62000, step=500)
    with c2:
        target_profit = st.number_input("목표 순수익 (만 원)", min_value=0, max_value=100000, value=3000, step=500)
        hold_months = st.number_input("예상 보유기간 (개월)", min_value=1, max_value=36, value=6, step=1)

    # 입찰가 슬라이더 (실시간 수익 변화 확인)
    min_bid = max(1000, int(appraisal * 0.4))
    max_bid = int(appraisal * 1.2)
    default_bid = int(appraisal * 0.8)
    bid_price = st.slider(
        "예상 낙찰가 조절 (만 원)",
        min_value=min_bid,
        max_value=max_bid,
        value=default_bid,
        step=500,
        help="슬라이더를 움직이면 예상 순수익과 수익률이 실시간으로 바뀝니다.",
    )
    bid_ratio = (bid_price / appraisal) * 100 if appraisal else 0.0
    st.caption(f"현재 설정 낙찰가: **{fmt_krw(bid_price)}** (감정가 대비 **{bid_ratio:.1f}%**)")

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

    # 비용 및 수익 자동 계산
    etc_fixed_cost = 150.0  # 법무사·등기·기타 부대비용 기본 추정치
    acq_cost = bid_price * acq_rate
    loan_amount = bid_price * (loan_ratio / 100.0)
    interest_cost = loan_amount * (loan_rate / 100.0) * (hold_months / 12.0)
    brokerage_cost = calc_brokerage_fee(sell_price)
    total_extra_cost = acq_cost + interest_cost + brokerage_cost + repair_cost + etc_fixed_cost

    net_profit = sell_price - bid_price - total_extra_cost
    my_cash = (bid_price - loan_amount) + acq_cost + repair_cost + etc_fixed_cost
    roi = (net_profit / my_cash * 100) if my_cash > 0 else 0.0

    # 목표 순수익 기준 최대 입찰가(입찰 상한가) 역산
    cost_factor = 1.0 + acq_rate + (loan_ratio / 100.0) * (loan_rate / 100.0) * (hold_months / 12.0)
    max_bid_limit = (sell_price - brokerage_cost - repair_cost - etc_fixed_cost - target_profit) / cost_factor

    # 신호등 판정
    if bid_price <= max_bid_limit and net_profit >= target_profit:
        sig_class, sig_title, sig_color = "hero-green", "🟢 입찰 검토 가능", "#34d399"
        sig_desc = f"입찰 상한가 대비 {fmt_krw(max_bid_limit - bid_price)} 여유가 있습니다."
    elif net_profit > 0 and bid_price <= max_bid_limit * 1.03:
        sig_class, sig_title, sig_color = "hero-yellow", "🟡 수익성 재검토 필요", "#fbbf24"
        sig_desc = f"목표 수익({fmt_krw(target_profit)})에 다소 못 미칩니다. 입찰가를 낮추세요."
    else:
        sig_class, sig_title, sig_color = "hero-red", "🔴 입찰 가격 초과 또는 수익성 부족", "#f87171"
        sig_desc = f"상한가보다 {fmt_krw(bid_price - max_bid_limit)} 비쌉니다. 추격 입찰 금지!"

    # 핵심 결과 카드 (신호등 + 예상 순수익 + 입찰 상한가)
    st.markdown(f"""
    <div class="hero-box {sig_class}">
        <div style="font-size:21px; font-weight:800; color:{sig_color};">{sig_title}</div>
        <div class="muted" style="margin-top:4px; color:#cbd5e1;">{sig_desc}</div>
        <div class="grid-2">
            <div class="sub-card">
                <div class="muted">예상 순수익 (세전)</div>
                <div class="val-xl" style="color:{'#34d399' if net_profit > 0 else '#f87171'};">{fmt_krw(net_profit)}</div>
                <div class="muted">목표 {fmt_krw(target_profit)}</div>
            </div>
            <div class="sub-card">
                <div class="muted">적정 입찰 상한가</div>
                <div class="val-xl" style="color:#60a5fa;">{fmt_krw(max_bid_limit)}</div>
                <div class="muted">감정가 대비 {(max_bid_limit / appraisal * 100):.1f}%</div>
            </div>
            <div class="sub-card">
                <div class="muted">내 현금 투자금</div>
                <div class="val-lg">{fmt_krw(my_cash)}</div>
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

    # 세부 비용 내역 (접기/펼치기)
    with st.expander("🧾 세부 부대비용 내역 보기", expanded=False):
        st.markdown(f"""
        <div class="cost-row"><span>취득 관련 비용 ({acq_rate*100:.1f}%)</span><b>{fmt_krw(acq_cost)}</b></div>
        <div class="cost-row"><span>대출이자 ({hold_months}개월, 연 {loan_rate:.1f}%)</span><b>{fmt_krw(interest_cost)}</b></div>
        <div class="cost-row"><span>매도 중개수수료 (추정)</span><b>{fmt_krw(brokerage_cost)}</b></div>
        <div class="cost-row"><span>명도·수리비 ({repair_preset.split()[0]})</span><b>{fmt_krw(repair_cost)}</b></div>
        <div class="cost-row"><span>기타 부대비용 (법무·등기 등)</span><b>{fmt_krw(etc_fixed_cost)}</b></div>
        <div class="cost-row" style="color:#fbbf24;"><span><b>총 부대비용 합계</b></span><b>{fmt_krw(total_extra_cost)}</b></div>
        """, unsafe_allow_html=True)

    # 임장 메모 탭 연동을 위해 세션에 저장
    st.session_state["calc_summary"] = (
        f"- 감정가: {fmt_krw(appraisal)} / 예상 급매가: {fmt_krw(sell_price)}\n"
        f"- 입찰 상한가(목표 {fmt_krw(target_profit)}): {fmt_krw(max_bid_limit)} ({max_bid_limit/appraisal*100:.1f}%)\n"
        f"- 시뮬레이션 낙찰가: {fmt_krw(bid_price)} → 예상 순수익 {fmt_krw(net_profit)} (ROI {roi:.1f}%)\n"
        f"- 판정: {sig_title}"
    )


# =========================================================
# TAB 2: 임대 수익 계산기 (월세)
# =========================================================
with tab2:
    r1, r2 = st.columns(2)
    with r1:
        r_bid = st.number_input("예상 낙찰가 (만 원)", min_value=1000, max_value=300000, value=10000, step=500, key="r_bid")
        r_deposit = st.number_input("임대 보증금 (만 원)", min_value=0, max_value=100000, value=1000, step=100)
        r_monthly = st.number_input("예상 월세 (만 원)", min_value=0, max_value=2000, value=75, step=5)
    with r2:
        r_loan_ratio = st.slider("대출 비율 (%)", min_value=0, max_value=85, value=70, step=5, key="r_loan")
        r_loan_rate = st.number_input("대출금리 (%)", min_value=1.0, max_value=12.0, value=4.8, step=0.1, key="r_rate")
        r_acq_rate = st.selectbox("취득·부대비용률 (%)", [4.6, 1.1, 5.0], index=0)

    r_loan_amt = r_bid * (r_loan_ratio / 100.0)
    r_acq_cost = r_bid * (r_acq_rate / 100.0) + 100.0  # 등기·법무비 100만 포함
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
        <div style="font-size:20px; font-weight:800; color:{r_col};">{r_sig}</div>
        <div class="grid-2">
            <div class="sub-card">
                <div class="muted">연간 투자수익률 (세전)</div>
                <div class="val-xl" style="color:{r_col};">{r_annual_yield:.2f}%</div>
                <div class="muted">연 순수익 {fmt_krw(r_net_monthly * 12)}</div>
            </div>
            <div class="sub-card">
                <div class="muted">월 순현금흐름</div>
                <div class="val-xl" style="color:{'#34d399' if r_net_monthly > 0 else '#f87171'};">{r_net_monthly:+.1f}만 원</div>
                <div class="muted">월세 {r_monthly}만 - 이자 {r_monthly_int:.1f}만</div>
            </div>
            <div class="sub-card">
                <div class="muted">총 실투자금</div>
                <div class="val-lg">{fmt_krw(r_my_cash)}</div>
                <div class="muted">취득·부대비 {fmt_krw(r_acq_cost)} 포함</div>
            </div>
            <div class="sub-card">
                <div class="muted">월 대출이자</div>
                <div class="val-lg">{r_monthly_int:.1f}만 원</div>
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

    st.markdown("**📋 아래 박스 오른쪽 위 복사 아이콘을 누르면 한 번에 복사됩니다.**")
    st.code(memo_text, language=None)
