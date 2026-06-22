import datetime
import json
import os
import streamlit as st

# 페이지 설정
st.set_page_config(page_title="캠퍼스 라이프 헬퍼", page_icon="🎓", layout="wide")

def load_academic_data():
    base_dir = os.path.dirname(os.path.abspath(__file__))
    file_name = os.path.join(base_dir, "my_data.json")
    
    default_info = {"semester_start": "2026-03-02", "semester_end": "2026-06-20"}
    default_profile = {"name": "학생", "status": "재학", "target_gpa": "A+"}
    default_timetable = {
        "월요일": [["Academic English", "국제관 312호"]],
        "화요일": [["일반물리학및연습", "아산이학관 433호"]],
        "수요일": [["Academic English", "국제관 312호"]],
        "목요일": [["일반물리학및연습", "아산이학관 433호"]],
        "금요일": [["SW프로그래밍의기초", "온라인 수업"]]
    }
    default_assignments = [{"subject": "파이썬 프로그래밍", "title": "기말고사 구현과제 제출", "due_date": "2026-06-24", "weight": 20}]
    default_exams = [{"subject": "미적분학및연습", "date": "2026-06-23", "time": "10:00", "room": "하나과학관 B111"}]
    
    if os.path.exists(file_name):
        try:
            with open(file_name, "r", encoding="utf-8") as f:
                data = json.load(f)
                return (
                    data.get("semester_info", default_info), 
                    data.get("user_profile", default_profile),
                    data.get("timetable", default_timetable), 
                    data.get("assignments", default_assignments),
                    data.get("exams", default_exams)
                )
        except Exception as e:
            st.error(f"⚠️ JSON 읽기 오류 발생: {e}")
    
    return default_info, default_profile, default_timetable, default_assignments, default_exams

# 데이터 로드
semester_info, user_profile, timetable, assignments, exams = load_academic_data()

# 시간 계산
today = datetime.date.today()
weekday_list = ["월요일", "화요일", "수요일", "목요일", "금요일", "토요일", "일요일"]
current_weekday = weekday_list[today.weekday()]

try:
    semester_start = datetime.datetime.strptime(semester_info.get("semester_start", "2026-03-02"), "%Y-%m-%d").date()
    semester_end = datetime.datetime.strptime(semester_info.get("semester_end", "2026-06-20"), "%Y-%m-%d").date()
except ValueError:
    semester_start = datetime.date(2026, 3, 2)
    semester_end = datetime.date(2026, 6, 20)

total_days = (semester_end - semester_start).days
elapsed_days = (today - semester_start).days
remaining_days = max(0, (semester_end - today).days)
progress_percent = max(0, min(100, int((elapsed_days / total_days) * 100))) if total_days > 0 else 100

# --- 사이드바: 프로필 정보 ---
st.sidebar.title("👤 학생 프로필")
st.sidebar.subheader(f"👋 {user_profile.get('name')}님")
st.sidebar.write(f"**상태:** {user_profile.get('status')}")
st.sidebar.write(f"**목표 학점:** :gem: {user_profile.get('target_gpa')}")
st.sidebar.divider()
st.sidebar.write(f"📅 **오늘 날짜:** {today} ({current_weekday})")

# --- 메인 대시보드 화면 ---
st.title("🎓 대학생 통합 학사 대시보드 시스템 v2.5")
st.caption("실시간 데이터 연동 및 학업 리스크 분석 웹 서비스")

# 1. 학기 진척도 상자
st.subheader("📆 학기 시간선 및 진척도")
col1, col2, col3 = st.columns(3)
col1.metric("개강일", str(semester_start))
col2.metric("종강일", str(semester_end))
col3.metric("종강까지 남은 시일", f"{remaining_days}일")

st.progress(progress_percent / 100)
st.caption(f"현재 학기가 **{progress_percent}%** 완료되었습니다.")
st.divider()

# 2. 오늘의 강의 & 주간 시간표 (레이아웃 나누기)
left_col, right_col = st.columns(2)

with left_col:
    st.subheader(f"🏫 오늘의 출석 및 강의실 안내 ({current_weekday})")
    if current_weekday in timetable and timetable[current_weekday]:
        for idx, (lecture, room) in enumerate(timetable[current_weekday], start=1):
            st.info(f"**{idx}교시** | {lecture} ➔ 📍 {room}")
    else:
        st.success("🎉 오늘은 정규 수업 일정이 없습니다! 자유로운 학업 활동을 권장합니다.")

with right_col:
    st.subheader("📅 이번 주 전체 강의 편성")
    for day in ["월요일", "화요일", "수요일", "목요일", "금요일"]:
        if day in timetable and timetable[day]:
            subjects = [course[0] for course in timetable[day]]
            st.text(f"• {day}: {', '.join(subjects)}")
        else:
            st.text(f"• {day}: 수업 없음")

st.divider()

# 3. 과제 및 시험 분석
st.subheader("📝 제출 마감 임박 과제 우선순위")
valid_assignments = []
total_weight = 0
critical_issues = 0
warning_issues = 0

for item in assignments:
    try:
        due = datetime.datetime.strptime(item["due_date"], "%Y-%m-%d").date()
        diff = (due - today).days
        total_weight += item.get("weight", 0)
        valid_assignments.append((diff, item))
    except ValueError:
        continue

valid_assignments.sort(key=lambda x: x[0])

if not valid_assignments:
    st.success("✓ 남은 과제가 전혀 없습니다! 여유로운 대학 생활을 즐기세요.")
else:
    table_data = []
    for diff_days, item in valid_assignments:
        status = "안정"
        if diff_days < 0: status = "만료"
        elif diff_days <= 3:
            status = "🔥 긴급"
            critical_issues += 1
        elif diff_days <= 7:
            status = "⚠️ 주의"
            warning_issues += 1
            
        dday = "제출 기한 지남" if diff_days < 0 else (f"D-Day" if diff_days == 0 else f"D-{diff_days}")
        table_data.append({
            "상태": status,
            "과목명": item['subject'],
            "과제 내용": item['title'],
            "마감일": item['due_date'],
            "잔여일수": dday,
            "반영 비중": f"{item.get('weight', 0)}%"
        })
    st.table(table_data)

# 시험 일정
st.subheader("✍️ 지정 시험 일정")
valid_exams = []
for exam in exams:
    try:
        exam_date = datetime.datetime.strptime(exam["date"], "%Y-%m-%d").date()
        exam_diff = (exam_date - today).days
        valid_exams.append((exam_diff, exam))
    except ValueError:
        continue

valid_exams.sort(key=lambda x: x[0])

if not valid_exams:
    st.info("🎉 현재 등록된 공식 시험 일정이 없습니다.")
else:
    for exam_diff, exam in valid_exams:
        if exam_diff < 0:
            st.error(f"[종료] {exam['subject']} | 시험이 종료되었습니다.")
        elif exam_diff == 0:
            st.error(f"💥 [오늘 시험!] {exam['subject']} | 시간: {exam['time']} | 장소: {exam['room']}")
        else:
            st.warning(f"📅 [대기] {exam['subject']} | 시간: {exam['time']} | 장소: {exam['room']} (D-{exam_diff}일 전)")

st.divider()

# 4. 학업 리스크 및 통계 보고
st.subheader("📊 학업 리스크 통계 분석 보고")
risk_score = (critical_issues * 50) + (warning_issues * 20)

if risk_score >= 100:
    st.error(f"**현재 학업 리스크 지수:** {risk_score}점 ➔ **상태: 심각 (즉시 공부 시작 필요)**")
    st.write("⚠ 과제 마감 임박 상태입니다. 밤샘 작업이 필요할 수 있습니다.")
elif risk_score >= 40:
    st.warning(f"**현재 학업 리스크 지수:** {risk_score}점 ➔ **상태: 경고 (일정 관리 요망)**")
    st.write("! 일주일 내 마감 과제가 있습니다. 미리 분배하여 작성하세요.")
else:
    st.success(f"**현재 학업 리스크 지수:** {risk_score}점 ➔ **상태: 안정 (쾌적)**")
    st.write("✓ 학사 일정이 매우 쾌적합니다. 규칙적인 복습을 진행하세요.")

st.divider()

# 5. 스마트 캠퍼스 생활 가이드 (식단추천)
st.subheader("🍱 안암 캠퍼스 스마트 생활 가이드")
menu_recommendations = {
    "월요일": ("따뜻한 미스터 국밥", "학기 초반입니다. 든든하게 먹고 한 주를 시작하세요!"),
    "화요일": ("맛 좋은 철남", "철남은 언제나 옳죠."),
    "수요일": ("중앙광장 근처 샌드위치", "가볍게 먹고 공강 시간을 활용해 과제를 마무리하세요."),
    "목요일": ("이공계 캠퍼스 주변 부대찌개", "체력이 떨어지는 목요일, 든든한 메뉴로 에너지를 보충하세요."),
    "금요일": ("KFC 치킨 1+1 행사와 맥주", "한 주 동안 고생 많았습니다! 종강을 바라보며 나에게 보상을 주세요.")
}
current_menu, tip_message = menu_recommendations.get(current_weekday, ("자유식", "균형 잡힌 식사를 하세요."))
st.info(f"🍴 **오늘의 추천 메뉴:** {current_menu}  \n💡 **맞춤형 학업 팁:** {tip_message}")