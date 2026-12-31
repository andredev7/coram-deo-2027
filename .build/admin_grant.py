from pathlib import Path
import sys

path = Path(sys.argv[1])
html = path.read_text(encoding="utf-8")

card_anchor = '<div class="admin-member-list" id="adminMemberList">'
card = """
  <div class="admin-invite-card" id="adminGrantCard" style="display:none">
    <h3>Conceder acesso administrativo</h3>
    <p>Somente a conta principal pode autorizar outra pessoa a acessar o painel. O acesso será ativado após a confirmação do e-mail.</p>
    <form class="admin-invite-form" id="adminGrantForm">
      <div class="admin-field" style="grid-column:1 / -1">
        <label for="adminGrantEmail">E-mail da pessoa</label>
        <input id="adminGrantEmail" type="email" maxlength="254" required placeholder="pessoa@email.com">
      </div>
      <button class="admin-primary" id="adminGrantSubmit" type="submit">Conceder acesso administrativo</button>
    </form>
  </div>
"""
if html.count(card_anchor) != 1:
    raise SystemExit("Falha: o local da lista de membros não foi encontrado de forma única.")
html = html.replace(card_anchor, card + "\n  " + card_anchor, 1)

render_anchor = "async function renderAdminMembers(){"
if html.count(render_anchor) != 1:
    raise SystemExit("Falha: a função de renderização dos membros não foi encontrada de forma única.")

render_prefix = """async function renderAdminMembers(){
 const adminGrantCard=$('adminGrantCard');
 if(adminGrantCard)adminGrantCard.style.display=currentUser?.id==='49e0e20a-f641-4980-9903-8a459f443910'?'block':'none';
 const grantForm=$('adminGrantForm');
 if(grantForm)grantForm.onsubmit=async function(event){
  event.preventDefault();
  if(currentUser?.id!=='49e0e20a-f641-4980-9903-8a459f443910')return;
  const email=$('adminGrantEmail').value.trim().toLowerCase();
  if(email.length>254||!/^[^\\s@]+@[^\\s@]+\\.[^\\s@]+$/.test(email)){
   showAdminMessage('Informe um endereço de e-mail válido.','error');return;
  }
  const btn=$('adminGrantSubmit');btn.disabled=true;btn.textContent='Concedendo…';
  try{
   const data=await callAdmin('grant_admin',{email});
   grantForm.reset();
   showAdminMessage(data?.message||'Autorização administrativa registrada.');
   await renderAdminMembers();
  }catch(error){showAdminMessage(translateAuthError(error),'error');}
  finally{btn.disabled=false;btn.textContent='Conceder acesso administrativo';}
 };
"""
html = html.replace(render_anchor, render_prefix, 1)

for token in ['id="adminGrantForm"', "callAdmin('grant_admin',{email})", "grantForm.onsubmit=async function(event)", "currentUser?.id!=='49e0e20a-f641-4980-9903-8a459f443910'"]:
    if token not in html:
        raise SystemExit("Falha na validação da interface: " + token)

path.write_text(html, encoding="utf-8")
print("Controle de concessão administrativa integrado ao painel.")
