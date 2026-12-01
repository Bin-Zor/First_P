'use strict';
const $ = id => document.getElementById(id);
const form = $('editor');
let employees = [], editing = null, busy = false;
async function request(path = '', options = {}) {
    const response = await fetch('/api/employees' + path, options);
    if (!response.ok) {
        const problem = await response.json().catch(() => ({}));
        throw new Error(Object.values(problem.errors || {}).flat().join(' ') || 'Anfrage fehlgeschlagen (' + response.status + ').');
    }
    return response.status === 204 ? null : response.json();
}
function render() {
    $('total').textContent = employees.length;
    $('departments').textContent = new Set(employees.map(e => e.department.toLowerCase())).size;
    const search = $('search').value.trim().toLowerCase();
    const matches = employees.filter(e => [e.name,e.email,e.department,e.role].some(s => s.toLowerCase().includes(search)));
    $('empty').hidden = matches.length > 0;
    $('rows').replaceChildren();
    for (const e of matches) {
        const row = document.createElement('tr');
        for (const [main, detail] of [[e.name,e.email],[e.department,e.role]]) {
            const cell = document.createElement('td');
            const strong = document.createElement('strong');
            strong.textContent = main;
            const small = document.createElement('small');
            small.textContent = detail;
            cell.append(strong,small); row.append(cell);
        }
        const cell = document.createElement('td'), actions = document.createElement('div');
        actions.className = 'actions';
        for (const [label, css, action] of [['Bearbeiten','secondary',() => edit(e)],['Löschen','danger',() => remove(e)]]) {
            const button = document.createElement('button');
            button.type = 'button'; button.className = css; button.textContent = label;
            button.disabled = busy; button.addEventListener('click',action); actions.append(button);
        }
        cell.append(actions); row.append(cell); $('rows').append(row);
    }
}
async function load() { employees = await request(); render(); }
function edit(e) {
    if (busy) return;
    editing = e.id;
    for (const key of ['name','email','department','role']) $(key).value = e[key];
    $('form-title').textContent = 'Mitarbeiter bearbeiten'; $('cancel').hidden = false; $('name').focus();
}
function reset() { editing = null; form.reset(); $('form-title').textContent = 'Mitarbeiter hinzufügen'; $('cancel').hidden = true; }
function setBusy(value) { busy = value; $('save').disabled = value; $('cancel').disabled = value; render(); }
async function remove(e) {
    if (busy || !confirm(e.name + ' wirklich löschen?')) return;
    setBusy(true);
    try {
        await request('/' + e.id, {method:'DELETE'});
        if (editing === e.id) reset();
        await load(); $('status').textContent = 'Eintrag gelöscht.';
    } catch (error) { $('status').textContent = error.message; }
    finally { setBusy(false); }
}
form.addEventListener('submit',async event => {
    event.preventDefault(); if (busy) return;
    const data = Object.fromEntries(new FormData(form));
    setBusy(true);
    try {
        await request(editing ? '/' + editing : '', {method:editing ? 'PUT':'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(data)});
        reset(); await load(); $('status').textContent = 'Eintrag gespeichert.';
    } catch (error) { $('status').textContent = error.message; }
    finally { setBusy(false); }
});
$('cancel').addEventListener('click',reset);
$('search').addEventListener('input',render);
load().catch(error => { $('status').textContent = error.message; });
