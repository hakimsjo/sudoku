"""Run against an Orca preview tab: python3 tests/browser-smoke.py PAGE_ID."""
import json
import subprocess
import sys

PAGE = sys.argv[1]


def browser(command, *args):
    result = subprocess.run(
        ["orca", "browser", command, "--page", PAGE, *args, "--json"],
        check=True, capture_output=True, text=True,
    )
    payload = json.loads(result.stdout)
    assert payload["ok"], payload
    errors = payload.get("result", {}).get("effects", {}).get("consoleErrors", [])
    assert not errors, errors
    return payload["result"]


def evaluate(expression):
    return json.loads(browser("eval", "--expression", f"JSON.stringify({expression})")["result"])


def click(selector):
    browser("click", "--selector", selector)


def check(condition, message):
    assert condition, message
    print(f"PASS {message}", flush=True)


browser("viewport", "--width", "1440", "--height", "1100")
click("#newGameBtn")
if evaluate("document.body.classList.contains('bg-dark')"):
    click("#toggleTheme")
click(".sudoku-cell:not(.prefilled)")
check(evaluate("selectedCell !== null"), "real board click selects a cell")
selected = evaluate("selectedCell")
click("#entryModeBtn")
check(evaluate("selectedCell") == selected, "mode toggle keeps selected cell")
check(evaluate("document.querySelector('#entryModeBtn').textContent === 'Notering' && document.querySelector('#entryModeBtn').getAttribute('aria-pressed') === 'true'"), "note mode has visible label and accessible pressed state")
for n in [1, 3, 5, 7, 9]:
    click(f'.num-btn[data-num="{n}"]')
check(evaluate("notesBoard[selectedCell[0]][selectedCell[1]].join(',')") == "1,3,5,7", "notes cap at four candidates")
click('.num-btn[data-num="3"]')
check(evaluate("notesBoard[selectedCell[0]][selectedCell[1]].join(',')") == "1,5,7", "candidate button toggles a note")
click('.completion-btn[data-num="7"]')
click("#toggleTheme")
before = evaluate("({initialBoard,currentBoard,notesBoard,selectedCell,entryMode,completedNumbers,dark:document.body.classList.contains('bg-dark')})")
browser("reload")
after = evaluate("({initialBoard,currentBoard,notesBoard,selectedCell,entryMode,completedNumbers,dark:document.body.classList.contains('bg-dark')})")
check(evaluate("document.querySelector('#entryModeBtn').textContent === 'Notering' && document.querySelector('#entryModeBtn').getAttribute('aria-pressed') === 'true'"), "reload restores note button state")
check(before == after, "reload preserves puzzle, candidates, selection, mode, completion and dark theme")
click("#entryModeBtn")
correct = evaluate("solution[selectedCell[0]][selectedCell[1]]")
wrong = correct % 9 + 1
click(f'.num-btn[data-num="{wrong}"]')
click("#checkBtn")
check(evaluate("document.querySelectorAll('.cell-incorrect').length") == 1, "check marks an incorrect entry")
check(evaluate("mistakeCount") == 1, "incorrect entry increments mistakes")
click(f'.num-btn[data-num="{correct}"]')
click("#checkBtn")
check(evaluate("document.querySelectorAll('.cell-correct').length") == 1, "check marks a correct entry")
click("#eraseBtn")
check(evaluate("currentBoard[selectedCell[0]][selectedCell[1]]") == 0, "erase removes a value")
click(".sudoku-cell.selected")
browser("keypress", "--key", "5")
check(evaluate("currentBoard[selectedCell[0]][selectedCell[1]]") == 5, "keyboard number enters a value")
browser("keypress", "--key", "Backspace")
check(evaluate("currentBoard[selectedCell[0]][selectedCell[1]]") == 0, "Backspace erases a value")
pair = evaluate("initialBoard.flatMap((row,r)=>row.map((n,c)=>({n,r,c}))).find(p=>!p.n && initialBoard[p.r].slice(p.c+1).includes(0))")
click(f'.sudoku-cell[data-row="{pair["r"]}"][data-col="{pair["c"]}"]')
browser("keypress", "--key", "ArrowRight")
check(evaluate("selectedCell[1]") > pair["c"], "arrow navigation skips given cells")
click('.num-btn[data-num="2"]')
saved = evaluate("currentBoard")
click("#clearBtn")
check(evaluate("document.activeElement.id") == "closeConfirmBtn", "confirmation receives focus")
browser("keypress", "--key", "Shift+Tab")
check(evaluate("document.activeElement.id") == "actionConfirmBtn", "dialog traps keyboard focus")
click("#cancelConfirmBtn")
check(evaluate("currentBoard") == saved, "cancel keeps the board")
click("#clearBtn")
click("#actionConfirmBtn")
check(evaluate("JSON.stringify(currentBoard) === JSON.stringify(initialBoard) && notesBoard.flat().every(n=>!n.length) && !completedNumbers.length && mistakeCount === 0"), "confirmed clear resets entries, notes, completions and mistakes")
for difficulty, holes in [("medium", 45), ("hard", 55)]:
    browser("select", "--selector", "#difficulty", "--value", difficulty)
    check(evaluate("initialBoard.flat().filter(n=>!n).length") == holes, f"{difficulty} difficulty creates the expected puzzle")
old = evaluate("initialBoard")
click("#newGameBtn")
check(evaluate("initialBoard") != old, "new game generates a different puzzle")
evaluate("localStorage.setItem('sudoku_highscores', JSON.stringify({hard:[123,{score:4000,time:52,mistakes:1}]})) || true")
click("#highscoreBtn")
check(evaluate("document.querySelector('#highscoreList').textContent.includes('äldre tidresultat') && document.querySelector('#highscoreList').textContent.includes('4000 poäng')"), "highscore displays old and current formats")
browser("keypress", "--key", "Escape")
check(evaluate("document.activeElement.id === 'highscoreBtn' && !document.querySelector('main').inert"), "Escape restores focus and background interaction")

# Seed a nearly solved puzzle; make the final move through real browser input.
evaluate("(() => { currentBoard=deepCopy(solution); const i=initialBoard.flat().findIndex(n=>!n); selectedCell=null; currentBoard[Math.floor(i/9)][i%9]=0; renderBoard(); return true; })()")
click(".sudoku-cell:not(.prefilled)")
correct = evaluate("solution[selectedCell[0]][selectedCell[1]]")
click(f'.num-btn[data-num="{correct}"]')
browser("wait", "--selector", "#winModal.show")
check(evaluate("!localStorage.getItem('sudoku_saved_game') && JSON.parse(localStorage.getItem('sudoku_highscores')).hard.length === 3"), "win opens modal, saves highscore and clears active save")
click("#viewHighscoreFromWinBtn")
check(evaluate("document.querySelector('#highscoreModal').classList.contains('show')"), "win dialog opens highscore")
browser("keypress", "--key", "Escape")
click("#newGameBtn")
evaluate("(() => { currentBoard=deepCopy(solution); const i=initialBoard.flat().findIndex(n=>!n); selectedCell=null; currentBoard[Math.floor(i/9)][i%9]=0; renderBoard(); return true; })()")
click(".sudoku-cell:not(.prefilled)")
correct = evaluate("solution[selectedCell[0]][selectedCell[1]]")
click(f'.num-btn[data-num="{correct % 9 + 1}"]')
browser("wait", "--selector", "#errorModal.show")
check(evaluate("document.querySelectorAll('.cell-incorrect').length") == 1, "full incorrect board preserves production error dialog and highlights")
click("#continueErrorBtn")
check(evaluate("!document.querySelector('main').inert"), "error dialog returns to playable board")
click("#newGameBtn")
for width in [320, 390, 700, 768, 1024, 1440]:
    browser("viewport", "--width", str(width), "--height", "900", *(["--mobile"] if width <= 700 else []))
    metrics = evaluate("(() => {const b=document.querySelector('.sudoku-board').getBoundingClientRect();return {overflow:document.documentElement.scrollWidth>innerWidth,square:Math.abs(b.width-b.height)<1,touch:[...document.querySelectorAll('.num-btn')].every(e=>{const r=e.getBoundingClientRect();return r.width>=44&&r.height>=44})};})()")
    check(not metrics["overflow"] and metrics["square"] and metrics["touch"], f"{width}px: no overflow, square board and 44px number targets")
    layout = evaluate("""(() => {
        const rect = s => document.querySelector(s).getBoundingClientRect();
        const buttons = [...document.querySelectorAll('.number-pad button')];
        const mode = rect('#entryModeBtn'), nine = rect('[data-num="9"].num-btn');
        const board = rect('.sudoku-board'), heading = rect('.completion-heading'), completion = rect('.number-completion');
        const font = getComputedStyle(document.querySelector('#entryModeBtn'));
        const canvas = document.createElement('canvas').getContext('2d'); canvas.font = font.font;
        return {
            ten: buttons.length === 10 && buttons[9].id === 'entryModeBtn',
            sameSize: buttons.every(b => Math.abs(b.getBoundingClientRect().width - mode.width)<0.1 && b.getBoundingClientRect().height === mode.height),
            afterNine: Math.abs(mode.top-nine.top)<1 && mode.left>nine.left,
            readable: canvas.measureText('Notering').width <= mode.width-4,
            completionAfterBoard: heading.top >= board.bottom && completion.top >= heading.bottom,
            mobileOrder: completion.bottom <= rect('.settings-row').top && completion.bottom <= rect('.number-pad').top,
            noIntro: !document.querySelector('.intro'),
        };
    })()""")
    check(all(value for key,value in layout.items() if key != "mobileOrder") and (width > 700 or layout["mobileOrder"]), f"{width}px: compact order, ten equal buttons, readable toggle directly after 9")
    if width in [320, 390, 1440]:
        click(".sudoku-cell:not(.prefilled)")
        selection = evaluate("selectedCell")
        click("#eraseBtn")
        click("#entryModeBtn")
        click('.num-btn[data-num="4"]')
        note_state = evaluate("({selectedCell,entryMode,notesBoard,currentBoard})")
        check(note_state["selectedCell"] == selection and note_state["entryMode"] == "note" and note_state["notesBoard"][selection[0]][selection[1]] == [4], f"{width}px: note toggle keeps selection")
        browser("reload")
        check(evaluate("({selectedCell,entryMode,notesBoard,currentBoard})") == note_state, f"{width}px: note and selection survive reload")
        click("#entryModeBtn")
        click('.num-btn[data-num="6"]')
        value_state = evaluate("({selectedCell,entryMode,notesBoard,currentBoard})")
        check(value_state["currentBoard"][selection[0]][selection[1]] == 6 and value_state["entryMode"] == "value", f"{width}px: value toggle enters value into same cell")
        browser("reload")
        check(evaluate("({selectedCell,entryMode,notesBoard,currentBoard})") == value_state, f"{width}px: value and selection survive reload")
check(evaluate("document.querySelectorAll('.sudoku-cell').length") == 81, "all 81 cells remain present")
check(evaluate("document.querySelector('#toggleTheme').getAttribute('aria-pressed')") == "true", "theme control exposes its state")
print("Browser smoke suite complete.")
