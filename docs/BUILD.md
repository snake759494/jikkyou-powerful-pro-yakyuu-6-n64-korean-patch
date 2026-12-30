# 빌드 방법

글꼴 파일과 원본 ROM, 에뮬레이터 코어는 저장소에 없으므로 아래처럼 준비합니다. (Windows, Git Bash 기준)

## 준비
폴더 하나(예: `game/`)를 만들고 그 안의 `work/`에 이 저장소를 둡니다.
- Python 3.11 이상, Pillow, NumPy, Keystone, Capstone
- `work/data/orig.z64` — 원본 `Jikkyou Powerful Pro Yakyuu 6 (Japan) (Rev 2).z64`(README의 해시와 일치)
- `work/fonts/` — `Galmuri7.ttf`, `Galmuri9.ttf`, `Galmuri11.ttf`, `Galmuri11-Bold.ttf`, `Galmuri11-Condensed.ttf`, `Galmuri14.ttf`
- `game/` — 나눔스퀘어 네오 `NanumSquareNeo-aLt·bRg·cBd·dEb·eHv.ttf`, 서울한강체 `SeoulHangangB·EB.ttf`
- 빈 폴더 `work/out/`, `work/data/f/`
- (화면 검사용) `work/tools/libretro/parallel_n64_libretro.dll` — libretro용 parallel_n64 코어, 빈 폴더 `work/shots/`

## 순서
`work/`에서 차례로 실행합니다.
1. `python tools/extract.py` — 원본 파일 505개 풀기 → `data/f/`
2. `python tools/build.py out/ko.z64` → MD5가 README의 결과 ROM과 같아야 합니다.
3. 차분 파일: `xdelta3 -e -0 -f -s 원본.z64 out/ko.z64 Jikkyou_Powerful_Pro_Yakyuu_6_N64_KO_v1.0.xdelta`

글꼴 판이나 Pillow 판이 다르면 글자 모양이 조금 달라져 MD5가 다를 수 있습니다.

## 파일
- `tr/ko/s*.txt` — 석세스 대본, `e0.txt` — 페넌트 대본, `tr/cs*.txt` — 메뉴·안내 문구, `tr/img/*.txt` — 그림 글자 지시서
- `meta/ids_*.json` — 원문 해시와 번역 번호, `names.json` — 원문 해시와 선수 이름, `cs.txt` — 문자열 자리와 길이
- `tools/build.py` — 빌드, `ko.py` — 글자 번호와 글꼴, `lib_asm.py`, `kbd.py` — 글자 출력 엔진과 조합형 자판
- `tools/img.py` — 그림 글자, `texko.py` — 구장·배경 간판, `hr3d.py`, `m3d.py` — 홈런 입체 글자, `title.py`, `oplogo.py` — 로고 자막
- `tools/klz.py`, `script.py`, `escript.py`, `scrref.py`, `estref.py`, `seg.py` — 압축, 대본, 주소 자료 읽기
- `tools/emu.py`, `play.py`, `life.py`, `pen.py`, `fin.py`, `ref_chk.py` 등 — 화면 없는 에뮬레이터와 검사 도구
