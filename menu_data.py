# menu_data.py

# 메뉴 카테고리 및 아이템
MENU_ITEMS = {
    "토스트": [
        {"name": "햄치즈 토스트", "price": 2800, "color": "#ffdd00"}, # 노랑
        {"name": "베이컨 베스트", "price": 3500, "color": "#ffaa00"}, # 주황
        {"name": "딥치즈 베이컨", "price": 4200, "color": "#ff8800"}, # 진주황
        {"name": "갈릭 베이컨 치즈", "price": 4800, "color": "#d4a017"}, # 갈색
        {"name": "아보카도 토스트", "price": 5200, "color": "#98fb98"}, # 연두
        {"name": "불고기 토스트", "price": 4500, "color": "#deb887"}, # 베이지
    ],
    "음료/사이드": [
        {"name": "아이스 아메리카노", "price": 2500, "color": "#6f4e37"}, # 커피색
        {"name": "복숭아 아이스티", "price": 2800, "color": "#ffa07a"}, 
        {"name": "딸기 쉐이크", "price": 3800, "color": "#ffb6c1"}, 
        {"name": "청포도 에이드", "price": 3500, "color": "#90ee90"},
        {"name": "해쉬 브라운", "price": 1500, "color": "#f0e68c"},
    ]
}

# 토스트 선택 시 뜨는 추가 옵션 (가격)
TOPPING_OPTIONS = {
    "계란 추가": 500,
    "치즈 추가": 500,
    "햄 추가": 700,
    "베이컨 추가": 1000
}