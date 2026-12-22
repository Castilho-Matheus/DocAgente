"""Pagina de chat simples (semana 4 bonus), servida pela propria API."""

PAGINA_CHAT = """<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>DocAgente — perguntas sobre documentos</title>
<style>
  body { font-family: system-ui, sans-serif; max-width: 720px;
         margin: 2rem auto; padding: 0 1rem; line-height: 1.5; }
  h1 { font-size: 1.4rem; }
  .aviso { color: #555; font-size: .9rem; }
  #historico div { margin: 1rem 0; padding: .75rem 1rem; border-radius: 8px; }
  .usuario { background: #eef2ff; }
  .agente { background: #f4f4f5; }
  .fontes { font-size: .85rem; color: #444; }
  form { display: flex; gap: .5rem; margin-top: 1rem; }
  input { flex: 1; padding: .6rem; font-size: 1rem; }
  button { padding: .6rem 1.2rem; font-size: 1rem; cursor: pointer; }
</style>
</head>
<body>
<h1>DocAgente</h1>
<p class="aviso">Pergunte sobre os documentos de exemplo (secretaria,
biblioteca e edital de bolsa — todos ficticios). A resposta cita o
trecho usado; sem base nos documentos, o agente recusa em vez de
inventar. Modo atual: <strong id="modo">…</strong>.</p>
<div id="historico"></div>
<form id="formulario">
  <input id="texto" placeholder="Ex.: qual o horario da secretaria?"
         autocomplete="off" required>
  <button type="submit">Perguntar</button>
</form>
<script>
const historico = document.getElementById('historico');
fetch('/health').then(r => r.json())
  .then(d => document.getElementById('modo').textContent = d.modo)
  .catch(() => document.getElementById('modo').textContent = '?');

function adicionar(classe, texto) {
  const div = document.createElement('div');
  div.className = classe;
  div.textContent = texto;
  historico.appendChild(div);
  return div;
}

document.getElementById('formulario').addEventListener('submit', async (e) => {
  e.preventDefault();
  const entrada = document.getElementById('texto');
  const pergunta = entrada.value.trim();
  if (!pergunta) return;
  entrada.value = '';
  adicionar('usuario', pergunta);
  const aguardando = adicionar('agente', 'Consultando os documentos…');
  try {
    const resposta = await fetch('/perguntas', {
      method: 'POST',
      headers: {'Content-Type': 'application/json'},
      body: JSON.stringify({texto: pergunta}),
    });
    const dados = await resposta.json();
    aguardando.textContent = dados.resposta;
    if (dados.fontes && dados.fontes.length) {
      const fontes = document.createElement('p');
      fontes.className = 'fontes';
      fontes.textContent = 'Fontes: ' +
        dados.fontes.map(f => f.chunk_id).join(', ');
      aguardando.appendChild(fontes);
    }
  } catch (erro) {
    aguardando.textContent = 'Erro ao consultar a API. Tente de novo.';
  }
});
</script>
</body>
</html>
"""
