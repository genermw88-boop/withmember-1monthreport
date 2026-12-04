import streamlit as st
import pandas as pd
import os
import urllib.request
import re
import random
from io import BytesIO
from PIL import Image, ImageDraw, ImageFont

# 페이지 기본 설정
st.set_page_config(
    page_title="월간 마케팅 보고서 생성기",
    page_icon="📊",
    layout="wide"
)

# --- [한글 폰트 자동 다운로드 및 설정] ---
font_path = "NanumGothic.ttf"
font_bold_path = "NanumGothicBold.ttf"

if not os.path.exists(font_path):
    font_url = "https://github.com/google/fonts/raw/main/ofl/nanumgothic/NanumGothic-Regular.ttf"
    urllib.request.urlretrieve(font_url, font_path)

if not os.path.exists(font_bold_path):
    font_bold_url = "https://github.com/google/fonts/raw/main/ofl/nanumgothic/NanumGothic-Bold.ttf"
    urllib.request.urlretrieve(font_bold_url, font_bold_path)

# 세션 스테이트 초기화
if "report_data" not in st.session_state:
    st.session_state.report_data = []


# --- [유틸리티 함수] ---
def generate_structured_sections(data_dict):
    secs = {
        "kw_sec": "",
        "review_sec": "",
        "news_sec": "",
        "exp_sec": "",
        "insta_sec": "",
    }

    # 1. 대표키워드 분석 (키워드가 있을 때만)
    keywords = data_dict.get('대표키워드', [])
    if keywords:
        kw_str = ", ".join(keywords)
        secs["kw_sec"] = (
            f"• [키워드 추출] 상권 검색량 및 전환율 데이터 기반 핵심 키워드 ({kw_str}) 선정 완료\n"
            f"• [SEO 최적화 세팅] 스마트블록 연관도 강화, 플레이스 대표설명 문구 및 검색 태그 구조화 완료"
        )

    # 2. 방문자 리뷰 및 답글 (둘 중 하나라도 0보다 클 때만)
    v_review = data_dict.get('방문자 리뷰 수', 0)
    r_count = data_dict.get('답글 수', 0)
    if v_review > 0 or r_count > 0:
        secs["review_sec"] = (
            f"• [리뷰 확보] 당월 신규 방문자 리뷰 {v_review}건 유입으로 매장 신뢰도 강화\n"
            f"• [고객 소통] 등록된 리뷰 100% 답글 완료({r_count}건)를 통한 플레이스 최적화 지수(SEO) 상승 반영"
        )

    # 3. 새소식 업로드 현황 (0보다 클 때만)
    n_count = data_dict.get('새소식 업로드 수', 0)
    if n_count > 0:
        news_templates = [
            f"• [정보 최신화] 당월 플레이스 새소식 {n_count}건 업로드를 통해 매장 프로모션 및 최신 정보를 잠재 고객에게 성공적으로 전달하였습니다.\n• [활성 지수 상승] 주기적인 정보 업데이트를 통해 네이버 플레이스 활동 지수를 높이고 검색 가시성을 강화했습니다.",
            f"• [고객 인게이지먼트] 월 {n_count}건의 새소식 발행으로 매장의 매력도를 어필하고 신규/재방문 유도 마케팅을 전개했습니다.\n• [알고리즘 최적화] 지속적인 페이지 업데이트 활동으로 플레이스 랭킹 알고리즘에 긍정적인 활성 데이터를 제공하였습니다.",
            f"• [브랜딩 강화] 총 {n_count}건의 소식 업데이트를 통해 브랜드 신뢰도를 제고하고 고객과의 온라인 소통 창구를 활성화했습니다.\n• [유입 활성화] 신규 소식 알림을 통한 타겟 고객의 트래픽 유입 및 플레이스 체류 시간 증대를 적극적으로 유도 중입니다."
        ]
        secs["news_sec"] = random.choice(news_templates)

    # 4. 체험단 / 기자단 배포 보고 (링크가 있을 때만)
    links = data_dict.get('리뷰링크', [])
    if links:
        link_cnt = len(links)
        exp_templates = [
            f"• [콘텐츠 배포] 타겟 키워드 관련 블로그/기자단 총 {link_cnt}건 배포 완료로 상권 노출 점유율 확대\n• [트래픽 유도] 매장 대표 키워드 검색 시 포털 상단 노출 및 플레이스 연관 트래픽 유입 가속화",
            f"• [바이럴 효과] 브랜드 신뢰도 제고를 위해 고품질 리뷰 콘텐츠 {link_cnt}건 집중 세팅 완료\n• [전환율 상승] 실사용 후기 기반의 키워드 마케팅 전개로 잠재 고객 방문 전환 유도",
            f"• [노출 강화] 스마트블록 및 블로그 탭 상단 노출을 목표로 체험단/기자단 {link_cnt}건 발행 완료\n• [지수 상승] 영수증 리뷰 및 플레이스 태그와 연계한 검색 알고리즘 지수 지속 강화"
        ]
        secs["exp_sec"] = random.choice(exp_templates)

    # 5. 인스타그램 게시물 보고 (인스타 링크 1개가 있을 때만)
    insta_link = data_dict.get('인스타링크', "").strip()
    if insta_link:
        insta_templates = [
            "• [콘텐츠 발행] 매장 분위기와 핵심 메뉴/서비스 강점을 담은 인스타그램 게시물 1건 발행 완료\n• [도달 및 반응 유도] 지역 및 업종 맞춤형 해시태그 세팅으로 잠재 고객 탐색 노출 및 프로필 유입 강화",
            "• [비주얼 브랜딩] 브랜드 톤앤매너에 맞춘 인스타그램 게시물 업로드로 매장 첫인상 및 호감도 제고\n• [방문 전환 연계] 시각적 소구력이 높은 피드 구성을 통해 매장 정보 확인 및 실제 방문 전환 유도",
            "• [SNS 채널 관리] 핵심 소식을 담은 인스타그램 콘텐츠 발행으로 잠재 고객 접점 및 채널 활성도 향상\n• [인지도 확산] 트렌디한 피드 구성으로 타겟 고객의 저장·공유 및 자연 트래픽 유입 기반 마련"
        ]
        secs["insta_sec"] = random.choice(insta_templates)

    return secs


# --- [메인 UI] ---
st.title("📊 월간 마케팅 보고서 생성기")

with st.form("report_form"):
    st.subheader("📝 마케팅 성과 데이터 입력")
    st.info("💡 입력하지 않은 항목(0건 또는 빈칸)은 최종 보고서에서 자동으로 생략됩니다.")

    col1, col2 = st.columns(2)
    with col1:
        store_name = st.text_input("매장명 *", placeholder="예: ㅁㄴㅇ")
    with col2:
        col2_1, col2_2, col2_3 = st.columns(3)
        with col2_1:
            visitor_review = st.number_input("이번 달 리뷰 수", min_value=0, step=1)
        with col2_2:
            reply_count = st.number_input("답글 관리 수", min_value=0, step=1)
        with col2_3:
            news_count = st.number_input("새소식 업로드 수", min_value=0, step=1)

    st.markdown("---")

    with st.expander("📌 대표키워드 설정 (최대 5개)", expanded=True):
        keywords = []
        k_cols = st.columns(5)
        for i in range(5):
            with k_cols[i]:
                kw = st.text_input(f"키워드 {i+1}", key=f"kw_{i}")
                keywords.append(kw)

    with st.expander("🔗 체험단 / 기자단 리뷰 링크 (최대 10개)", expanded=True):
        links = []
        l_cols1, l_cols2 = st.columns(2)
        for i in range(10):
            col = l_cols1 if i < 5 else l_cols2
            with col:
                link = st.text_input(f"리뷰 링크 {i+1}", key=f"link_{i}", placeholder="https://...")
                links.append(link)

    with st.expander("📸 인스타그램 게시물 링크 (1개)", expanded=True):
        insta_link = st.text_input(
            "인스타 게시물 링크",
            key="insta_link_single",
            placeholder="https://www.instagram.com/p/..."
        )

    st.markdown("---")

    st.subheader("💬 항목별 상세 내용 직접 수정 (선택사항)")

    custom_kw_sec = st.text_area("1) 대표키워드 분석 내용", placeholder="비워두시면 자동 생성됩니다. (키워드를 입력했을 경우)", height=70)
    custom_review_sec = st.text_area("2) 방문자 리뷰/답글 내용", placeholder="비워두시면 자동 생성됩니다. (리뷰/답글 수 입력 시)", height=70)
    custom_news_sec = st.text_area("3) 새소식 업로드 보고 내용", placeholder="비워두시면 마케팅 전문 텍스트가 자동 생성됩니다. (새소식 수 입력 시)", height=70)
    custom_exp_sec = st.text_area("4) 체험단/기자단 배포 보고 내용", placeholder="비워두시면 자동 생성됩니다. (리뷰 링크 입력 시)", height=70)
    custom_insta_sec = st.text_area("5) 인스타그램 게시물 보고 내용", placeholder="비워두시면 자동 생성됩니다. (인스타 게시물 링크 입력 시)", height=70)

    submitted = st.form_submit_button("🚀 보고서 생성")

    if submitted:
        if store_name:
            valid_keywords = [k.strip() for k in keywords if k.strip()]
            valid_links = [l.strip() for l in links if l.strip()]
            valid_insta_link = insta_link.strip()

            temp_data = {
                "매장명": store_name,
                "방문자 리뷰 수": visitor_review,
                "답글 수": reply_count,
                "새소식 업로드 수": news_count,
                "대표키워드": valid_keywords,
                "리뷰링크": valid_links,
                "인스타링크": valid_insta_link,
            }

            auto_secs = generate_structured_sections(temp_data)

            temp_data["kw_sec"] = custom_kw_sec.strip() if custom_kw_sec.strip() else auto_secs["kw_sec"]
            temp_data["review_sec"] = custom_review_sec.strip() if custom_review_sec.strip() else auto_secs["review_sec"]
            temp_data["news_sec"] = custom_news_sec.strip() if custom_news_sec.strip() else auto_secs["news_sec"]
            temp_data["exp_sec"] = custom_exp_sec.strip() if custom_exp_sec.strip() else auto_secs["exp_sec"]
            temp_data["insta_sec"] = custom_insta_sec.strip() if custom_insta_sec.strip() else auto_secs["insta_sec"]

            st.session_state.report_data.append(temp_data)
            st.success(f"[{store_name}] 보고서가 성공적으로 생성되었습니다!")
        else:
            st.error("매장명은 필수 입력 사항입니다.")


# --- [이미지 생성 엔진] ---
def create_fitted_single_line_image(data):
    img_width = 1200
    margin = 40

    try:
        title_font = ImageFont.truetype(font_bold_path, 32)
        section_font = ImageFont.truetype(font_bold_path, 19)
        kpi_title_font = ImageFont.truetype(font_bold_path, 13)
        kpi_val_font = ImageFont.truetype(font_bold_path, 22)
        body_font = ImageFont.truetype(font_path, 14)
    except:
        title_font = section_font = kpi_title_font = kpi_val_font = body_font = ImageFont.load_default()

    # 이미지 높이를 넉넉하게 잡고 나중에 크롭
    img = Image.new("RGB", (img_width, 3000), color=(248, 250, 252))
    draw = ImageDraw.Draw(img)

    # 1. 상단 헤더
    h_header = 90
    draw.rectangle([(0, 0), (img_width, h_header)], fill=(15, 23, 42))
    draw.text((margin, 28), f"{data['매장명']} 월간 보고서", font=title_font, fill=(255, 255, 255))

    y = h_header + 30

    def draw_card(x1, y1, x2, y2, bg=(255, 255, 255), border=(226, 232, 240), accent=None):
        draw.rectangle([(x1, y1), (x2, y2)], fill=bg, outline=border, width=1)
        if accent:
            draw.rectangle([(x1, y1), (x1 + 5, y2)], fill=accent)

    # 2. 핵심 성과 지표 요약 (KPI) - 입력된 데이터만 표시
    kpis = []
    if data['방문자 리뷰 수'] > 0:
        kpis.append({"title": "당월 방문자 리뷰", "val": f"{data['방문자 리뷰 수']} 건", "color": (15, 23, 42)})
    if data['답글 수'] > 0:
        kpis.append({"title": "고객 답글 관리", "val": f"{data['답글 수']} 건", "color": (15, 23, 42)})
    if data['새소식 업로드 수'] > 0:
        kpis.append({"title": "새소식 업로드 발행", "val": f"{data['새소식 업로드 수']} 건", "color": (245, 158, 11)})
    if data.get('인스타링크'):
        kpis.append({"title": "인스타그램 게시물", "val": "1 건", "color": (219, 39, 119)})

    if kpis:
        draw.text((margin, y), "핵심 성과 지표 요약", font=section_font, fill=(15, 23, 42))
        y += 32

        gap = 16
        card_w = (img_width - (margin * 2) - (gap * (len(kpis) - 1))) // len(kpis)

        for i, kpi in enumerate(kpis):
            cx = margin + (card_w + gap) * i
            draw_card(cx, y, cx + card_w, y + 85, accent=kpi["color"])
            draw.text((cx + 16, y + 14), kpi["title"], font=kpi_title_font, fill=(100, 116, 139))
            draw.text((cx + 16, y + 40), kpi["val"], font=kpi_val_font, fill=(15, 23, 42))

        y += 85 + 32

    # 3. 본문 세부 섹션 렌더링 함수
    def render_single_line_section(title, raw_text, cur_y, accent_col=(15, 23, 42), bg_col=(255, 255, 255), border_col=(226, 232, 240)):
        if not raw_text:
            return cur_y

        draw.text((margin, cur_y), title, font=section_font, fill=(15, 23, 42))
        cur_y += 32

        lines = [line.strip() for line in raw_text.split('\n') if line.strip()]
        block_h = max(60, len(lines) * 26 + 18)

        draw_card(margin, cur_y, img_width - margin, cur_y + block_h, bg=bg_col, border=border_col, accent=accent_col)

        ly = cur_y + 14
        for line in lines:
            draw.text((margin + 18, ly), line, font=body_font, fill=(30, 41, 59))
            ly += 26

        return cur_y + block_h + 32

    # [섹션 1] 대표키워드 분석
    y = render_single_line_section("대표키워드 분석 및 SEO 세팅 보고", data.get('kw_sec', ''), y, accent_col=(14, 165, 233))

    # [섹션 2] 리뷰 및 답글
    y = render_single_line_section("방문자 리뷰 및 고객 답글 관리 보고", data.get('review_sec', ''), y, accent_col=(15, 23, 42))

    # [섹션 3] 새소식 업로드 현황
    y = render_single_line_section("플레이스 새소식 업데이트 및 활성화 보고", data.get('news_sec', ''), y, accent_col=(245, 158, 11))

    # [섹션 4] 체험단 / 기자단 배포 보고 및 리스트
    if data.get('exp_sec') or data.get('리뷰링크'):
        draw.text((margin, y), "체험단 / 기자단 배포 보고 및 리스트", font=section_font, fill=(15, 23, 42))
        y += 32

        exp_lines = [line.strip() for line in data.get('exp_sec', '').split('\n') if line.strip()]
        links = data.get('리뷰링크', [])

        link_section_h = (len(links) * 24) if links else 24
        card_h = max(70, (len(exp_lines) * 26) + link_section_h + 28)

        draw_card(margin, y, img_width - margin, y + card_h, accent=(2, 132, 199))

        ly = y + 14
        for line in exp_lines:
            draw.text((margin + 18, ly), line, font=body_font, fill=(30, 41, 59))
            ly += 26

        if exp_lines:
            ly += 6

        if links:
            for i, link in enumerate(links):
                draw.text((margin + 18, ly), f"{i+1}. {link}", font=body_font, fill=(2, 132, 199))
                ly += 24
        else:
            draw.text((margin + 18, ly), "등록된 리뷰 링크가 없습니다.", font=body_font, fill=(148, 163, 184))

        y += card_h + 32

    # [섹션 5] 인스타그램 게시물 보고 및 링크
    if data.get('insta_sec') or data.get('인스타링크'):
        draw.text((margin, y), "인스타그램 게시물 운영 보고", font=section_font, fill=(15, 23, 42))
        y += 32

        insta_lines = [line.strip() for line in data.get('insta_sec', '').split('\n') if line.strip()]
        insta_link = data.get('인스타링크', "").strip()

        link_section_h = 24 if insta_link else 0
        insta_card_h = max(70, (len(insta_lines) * 26) + link_section_h + 28)

        draw_card(margin, y, img_width - margin, y + insta_card_h, accent=(219, 39, 119))

        ly = y + 14
        for line in insta_lines:
            draw.text((margin + 18, ly), line, font=body_font, fill=(30, 41, 59))
            ly += 26

        if insta_link:
            if insta_lines:
                ly += 6
            draw.text((margin + 18, ly), f"게시물 링크: {insta_link}", font=body_font, fill=(219, 39, 119))

        y += insta_card_h + 32

    # 하단 크롭
    final_y = max(h_header + 40, y - 10)
    cropped_img = img.crop((0, 0, img_width, final_y))

    buf = BytesIO()
    cropped_img.save(buf, format="PNG")
    return buf.getvalue()


# --- [3] 결과 출력 ---
if st.session_state.report_data:
    st.divider()
    st.subheader("📤 생성된 보고서 및 카톡 전달 문구")

    for idx, data in enumerate(st.session_state.report_data):
        with st.container():
            col1, col2 = st.columns([1.2, 1])

            with col1:
                st.markdown(f"### 🖼️ [{data['매장명']}] 월간 보고서 이미지")
                img_bytes = create_fitted_single_line_image(data)
                st.image(img_bytes, use_container_width=True)

                st.download_button(
                    label=f"📥 {data['매장명']} 보고서 이미지(PNG) 다운로드",
                    data=img_bytes,
                    file_name=f"월간보고서_{data['매장명']}.png",
                    mime="image/png",
                    key=f"dl_btn_{idx}"
                )

            with col2:
                st.markdown(f"### 📱 [{data['매장명']}] 카톡 발송용 통합 요약 리포트")

                kakao_text = f"안녕하세요 대표님! [{data['매장명']}] 월간 마케팅 통합 보고서 전달드립니다.\n\n"

                # 핵심 성과 요약 (조건부 추가)
                kpi_lines = []
                if data['방문자 리뷰 수'] > 0:
                    kpi_lines.append(f"• 당월 방문자 리뷰: {data['방문자 리뷰 수']}건 유입")
                if data['답글 수'] > 0:
                    kpi_lines.append(f"• 고객 답글 관리: {data['답글 수']}건 (100% 완료)")
                if data['새소식 업로드 수'] > 0:
                    kpi_lines.append(f"• 플레이스 새소식: 당월 {data['새소식 업로드 수']}건 업로드 완료")
                if data.get('인스타링크'):
                    kpi_lines.append("• 인스타그램 게시물: 당월 1건 발행 완료")

                if kpi_lines:
                    kakao_text += "📌 [월간 핵심 성과 요약]\n" + "\n".join(kpi_lines) + "\n\n"

                # 주요 마케팅 집행 현황 (조건부 추가)
                exec_lines = []
                kw_str = ", ".join(data['대표키워드']) if data['대표키워드'] else ""
                link_count = len(data['리뷰링크'])

                if data['새소식 업로드 수'] > 0 or data.get('news_sec'):
                    exec_lines.append("• 플레이스 활성화: 새소식 업로드를 통한 최적화 지수(SEO) 상승 및 최신 정보 제공")
                if data['대표키워드'] or data.get('kw_sec'):
                    exec_lines.append(f"• 대표키워드 최적화: ({kw_str}) 상권 분석 기반 핵심 태그 구조화 완료")
                if data['리뷰링크'] or data.get('exp_sec'):
                    exec_lines.append(f"• 체험단/기자단 배포: 당월 총 {link_count}건 콘텐츠 배포 완료")
                if data.get('인스타링크') or data.get('insta_sec'):
                    exec_lines.append("• 인스타그램 운영: 당월 1건 게시물 발행 완료")

                if exec_lines:
                    kakao_text += "📌 [주요 마케팅 집행 현황]\n" + "\n".join(exec_lines) + "\n\n"

                # 리뷰 링크 (조건부 추가)
                if data['리뷰링크']:
                    kakao_text += "🔗 [체험단 / 기자단 배포 링크 리스트]\n"
                    for i, link in enumerate(data['리뷰링크']):
                        kakao_text += f"{i+1}. {link}\n"
                    kakao_text += "\n"

                # 인스타 링크 (조건부 추가)
                if data.get('인스타링크'):
                    kakao_text += f"📸 [인스타그램 게시물 링크]\n{data['인스타링크']}\n\n"

                kakao_text += (
                    f"📄 상세 항목별 세부 리포트는 함께 첨부해 드린 보고서 이미지를 확인해 주세요!\n"
                    f"궁금하신 사항은 언제든 편하게 말씀해 주세요. 감사합니다. :)"
                )

                st.text_area("카톡 전송 문구 전체 복사", value=kakao_text, height=450, key=f"kakao_txt_{idx}")

            st.markdown("---")

    if st.button("🗑️ 전체 데이터 초기화"):
        st.session_state.report_data = []
        st.rerun()
