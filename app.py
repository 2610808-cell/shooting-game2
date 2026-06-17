import streamlit as st
import random

# 페이지 설정
st.set_page_config(page_title="Retro Space Invaders", layout="centered")

st.title("🌌 오락실 스타일 레트로 우주 슈팅")
st.write("마치 오락실 게임처럼! 키보드 방향키 대신 패널 버튼으로 빠르게 조작하세요.")

# --- 게임 상태 초기화 ---
if "player_x" not in st.session_state:
    st.session_state.player_x = 350
    st.session_state.player_y = 420
    st.session_state.weapon_level = 1
    st.session_state.round_num = 1
    st.session_state.enemies_killed = 0
    st.session_state.enemies_required = 5
    st.session_state.enemies = []
    st.session_state.boss = None
    st.session_state.game_over = False
    st.session_state.score = 0
    st.session_state.bullets = [] # 연사 속도감을 위한 미사일 위치 기억

def reset_game():
    st.session_state.player_x = 350
    st.session_state.player_y = 420
    st.session_state.weapon_level = 1
    st.session_state.round_num = 1
    st.session_state.enemies_killed = 0
    st.session_state.enemies_required = 5
    st.session_state.enemies = []
    st.session_state.boss = None
    st.session_state.game_over = False
    st.session_state.score = 0
    st.session_state.bullets = []

def spawn_enemy():
    if not st.session_state.boss and len(st.session_state.enemies) < 4 and st.session_state.enemies_killed < st.session_state.enemies_required:
        st.session_state.enemies.append({
            "x": random.randint(50, 650),
            "y": random.randint(30, 120),
            "type": random.choice(["scout", "fighter"]) # 적 종류 다양화
        })

# 보스 스폰 조건
if not st.session_state.boss and st.session_state.enemies_killed >= st.session_state.enemies_required and len(st.session_state.enemies) == 0:
    st.session_state.boss = {"x": 280, "y": 40, "hp": st.session_state.round_num * 8, "max_hp": st.session_state.round_num * 8, "dir": 1}

if not st.session_state.game_over:
    spawn_enemy()

# --- 게임 인터페이스 및 상태 표시 ---
if st.session_state.game_over:
    st.error(f"💥 GAME OVER! 최종 점수: {st.session_state.score}")
    if st.button("🔄 코인 넣고 다시 시작 (R)", use_container_width=True):
        reset_game()
        st.rerun()
else:
    col1, col2, col3 = st.columns(3)
    col1.metric("STAGE", f"STAGE {st.session_state.round_num}")
    col2.metric("WEAPON", f"LV {st.session_state.weapon_level}")
    col3.metric("SCORE", f"{st.session_state.score} PTS")

    if st.session_state.boss:
        st.warning(f"🚨 WARNING: 거대 보스 출현! (HP: {st.session_state.boss['hp']} / {st.session_state.boss['max_hp']})")
    else:
        st.info(f"👾 다음 구역까지 남은 적: {max(0, st.session_state.enemies_required - st.session_state.enemies_killed)} 기")

    # --- 🎮 오락실 조작 패널 ---
    st.write("### 🕹️ 아케이드 컨트롤러")
    move_col1, move_col2, move_col3, action_col = st.columns([1, 1, 1, 2])
    
    # 버튼을 누를 때마다 적들이 전진하고 미사일이 날아가는 턴제 스피드 방식 유도
    with move_col1:
        if st.button("◀ LEFT", use_container_width=True):
            st.session_state.player_x = max(50, st.session_state.player_x - 40)
    with move_col2:
        if st.button("▲ UP", use_container_width=True):
            st.session_state.player_y = max(250, st.session_state.player_y - 40)
        if st.button("▼ DOWN", use_container_width=True):
            st.session_state.player_y = min(430, st.session_state.player_y + 40)
    with move_col3:
        if st.button("RIGHT ▶", use_container_width=True):
            st.session_state.player_x = min(630, st.session_state.player_x + 40)
            
    with action_col:
        # 오락실의 연사 속도감을 재현하기 위해 데미지 대폭 상향 및 자동 타격 범위 넓힘
        if st.button("⚡ 미사일 고속 연사!!", type="primary", use_container_width=True):
            if st.session_state.boss:
                damage = st.session_state.weapon_level * 2 # 미사일 위력 증가
                st.session_state.boss["hp"] -= damage
                st.toast(f"💥 보스 직격! 데미지 {damage}!")
                
                if st.session_state.boss["hp"] <= 0:
                    st.session_state.boss = None
                    st.session_state.round_num += 1
                    st.session_state.enemies_killed = 0
                    st.session_state.enemies_required += 3
                    if st.session_state.weapon_level < 3:
                        st.session_state.weapon_level += 1
                    st.success("🏆 보스 파괴 완료! 신형 무기 장비 장착!")
                    st.session_state.score += 1000
            elif st.session_state.enemies:
                # 미사일 속도가 빨라진 연출로 한 번에 여러 기 타격 가능
                killed_count = min(len(st.session_state.enemies), st.session_state.weapon_level)
                for _ in range(killed_count):
                    st.session_state.enemies.pop(0)
                    st.session_state.enemies_killed += 1
                    st.session_state.score += 150
                st.toast(f"🚀 미사일 쾌속 발사! 적 {killed_count}기 격추!")
            else:
                st.toast("하늘로 미사일을 난사했습니다!")

            # 보스 좌우 이동 패턴 적용
            if st.session_state.boss:
                st.session_state.boss["x"] += 30 * st.session_state.boss["dir"]
                if st.session_state.boss["x"] <= 100 or st.session_state.boss["x"] >= 500:
                    st.session_state.boss["dir"] *= -1

            # 적 기습 하강 (게임오버 조건 강화로 오락실 긴장감 조성)
            for enemy in st.session_state.enemies:
                enemy["y"] += random.randint(15, 30)
                if enemy["y"] >= st.session_state.player_y - 20 and abs(enemy["x"] - st.session_state.player_x) < 60:
                    st.session_state.game_over = True

    # --- 🎨 100% SVG로 구현한 고품질 우주선 그래픽 화면 ---
    svg_content = f"""
    <svg width="700" height="500" style="background-color:#050510; border:3px solid #4a5568; border-radius: 12px; box-shadow: 0 0 20px rgba(0,255,255,0.2);">
        <circle cx="100" cy="80" r="1" fill="#fff" opacity="0.5"/>
        <circle cx="300" cy="200" r="1.5" fill="#fff" opacity="0.8"/>
        <circle cx="600" cy="120" r="1" fill="#fff" opacity="0.4"/>
        <circle cx="200" cy="400" r="2" fill="#ff0" opacity="0.6"/>
        <circle cx="500" cy="300" r="1" fill="#fff" opacity="0.7"/>

        <g transform="translate({st.session_state.player_x}, {st.session_state.player_y})">
            <polygon points="15,45 25,65 35,45" fill="#ff4500" />
            <polygon points="25,0 5,40 45,40" fill="#e2e8f0" stroke="#4a5568" stroke-width="2"/>
            <cyan><ellipse cx="25" cy="25" rx="6" ry="12" fill="#00ffff"/></cyan>
            <rect x="0" y="25" width="4" height="15" fill="#cbd5e1" />
            <rect x="46" y="25" width="4" height="15" fill="#cbd5e1" />
            <rect x="20" y="40" width="10" height="6" fill="#4a5568" />
        </g>
    """
    
    # 👾 일반 적 우주선 그리기 (인베이더 스타일 외계선)
    for enemy in st.session_state.enemies:
        color = "#ff3366" if enemy["type"] == "fighter" else "#ff9900"
        svg_content += f"""
        <g transform="translate({enemy['x']}, {enemy['y']})">
            <path d="M 0,10 Q 20,-10 40,10 Q 30,30 20,20 Q 10,30 0,10 Z" fill="{color}" />
            <circle cx="13" cy="10" r="3" fill="#fff" />
            <circle cx="27" cy="10" r="3" fill="#fff" />
            <line x1="10" y1="20" x2="5" y2="28" stroke="{color}" stroke-width="3" />
            <line x1="30" y1="20" x2="35" y2="28" stroke="{color}" stroke-width="3" />
        </g>
        """
        
    # 👑 거대 메카닉 보스 우주선 그리기
    if st.session_state.boss:
        bx = st.session_state.boss["x"]
        by = st.session_state.boss["y"]
        svg_content += f"""
        <g transform="translate({bx}, {by})">
            <polygon points="0,20 70,0 140,20 120,60 20,60" fill="#44337a" stroke="#7928ca" stroke-width="3"/>
            <rect x="55" y="40" width="30" height="30" fill="#1a202c" />
            <circle cx="70" cy="55" r="10" fill="#00ffff" />
            <ellipse cx="70" cy="30" rx="75" ry="35" fill="none" stroke="#00ffff" stroke-width="1" stroke-dasharray="5,5" />
        </g>
        """

    svg_content += "</svg>"
    st.components.v1.html(svg_content, height=520)
