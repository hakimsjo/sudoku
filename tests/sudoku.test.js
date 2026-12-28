const { test } = require('node:test');
const assert = require('node:assert/strict');
const { readFileSync } = require('node:fs');
const { runInContext, createContext } = require('node:vm');

function game() {
    const storage = new Map();
    const classes = new Set(['bg-light']);
    const context = createContext({
        document: {
            addEventListener() {},
            body: { classList: {
                contains: name => classes.has(name),
                toggle(name, enabled) { enabled ? classes.add(name) : classes.delete(name); }
            } }
        },
        localStorage: {
            getItem: key => storage.get(key) ?? null,
            setItem: (key, value) => storage.set(key, value),
            removeItem: key => storage.delete(key)
        }
    });
    runInContext(readFileSync('sudoku.js', 'utf8'), context);
    return { storage, classes, run: source => runInContext(source, context) };
}

for (const difficulty of ['easy', 'medium', 'hard']) {
    test(`${difficulty}: valid puzzle, unique solution and matching givens`, () => {
        const { run } = game();
        run(`generateBoard('${difficulty}')`);
        assert.equal(run('isValidPuzzle(initialBoard)'), true);
        assert.equal(run('isValidSolution(solution)'), true);
        assert.equal(run('countSolutions(initialBoard)'), 1);
        assert.equal(run('initialBoard.every((row, r) => row.every((n, c) => n === 0 || n === solution[r][c]))'), true);
        assert.equal(run('initialBoard.flat().filter(n => n === 0).length'), { easy: 30, medium: 45, hard: 55 }[difficulty]);
    });
}

test('existing saved games keep values, notes, timer, theme and completed numbers', () => {
    const first = game();
    first.run(`generateBoard('easy'); currentBoard[0][0] = 4; notesBoard[0][1] = [1, 3]; selectedCell = [0, 1]; timer = 127; entryMode = 'note'; mistakeCount = 2; mistakeHistory = ['0-0-4']; completedNumbers = [2, 8];`);
    first.classes.add('bg-dark');
    first.run('saveGameState()');
    const saved = first.storage.get('sudoku_saved_game');
    const restored = game();
    restored.storage.set('sudoku_saved_game', saved);
    assert.equal(restored.run('restoreSavedGame()'), true);
    restored.run('saveGameState()');
    assert.deepEqual(JSON.parse(restored.storage.get('sudoku_saved_game')), JSON.parse(saved));
    assert.equal(restored.classes.has('bg-dark'), true);
});

test('older save without completed number tracker still restores', () => {
    const { run, storage } = game();
    run('generateBoard("easy"); saveGameState()');
    const saved = JSON.parse(storage.get('sudoku_saved_game'));
    delete saved.completedNumbers;
    storage.set('sudoku_saved_game', JSON.stringify(saved));
    assert.equal(run('restoreSavedGame()'), true);
    assert.equal(run('completedNumbers.length'), 0);
});

test('invalid saved JSON recovers cleanly', () => {
    const { run, storage } = game();
    storage.set('sudoku_saved_game', '{bad json');
    assert.equal(run('restoreSavedGame()'), false);
    assert.equal(storage.has('sudoku_saved_game'), false);
});

test('legacy time-only highscores and current score entries stay readable', () => {
    const { run } = game();
    assert.equal(run('getTimeValue(123)'), 123);
    assert.equal(run('getScoreValue(123)'), -123);
    assert.equal(run('getTimeValue({ time: 52, score: 4000 })'), 52);
    assert.equal(run('getScoreValue({ time: 52, score: 4000 })'), 4000);
});
