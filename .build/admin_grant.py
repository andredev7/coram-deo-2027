from pathlib import Path
import sys

path = Path(sys.argv[1])
html = path.read_text(encoding="utf-8")

card_anchor = '<div class="admin-member-list" id="adminMemberList">'
card = """
  <div class="admin-invite-card" id="adminGrantCard" style="display:none">
    <h3>Conceder acesso administrativo</h3>
    <p>Somente sua conta principal pode autorizar outra pessoa a acessar o painel. O acesso será ativado após a confirmação do e-mail.</p>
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
    raise SystemExit("Não foi possível localizar o ponto da lista de membros.")
html = html.replace(card_anchor, card + "\\n  " + card_anchor, 1)

load_anchor = "const adminNav=$('adminNav');if(adminNav)adminNav.style.display=currentProfile.is_admin?'flex':'none';"
if html.count(load_anchor) != 1:
    raise SystemExit("Não foi possível localizar a atualização do menu administrativo.")
html = html.replace(
    load_anchor,
    load_anchor + "\n  const adminGrantCard=$('adminGrantCard');if(adminGrantCard)adminGrantCard.style.display=user.id==='49e0e20a-f641-4980-9903-8a459f443910'?'block':'none';",
    1
)

handler_anchor = "async function inviteAdminMember(event){"
handler = """
async function grantAdminAccess(event){
 event.preventDefault();
 if(currentUser?.id!=='49e0e20a-f641-4980-9903-8a459f443910')return;
 const email=$('adminGrantEmail').value.trim().toLowerCase();
 if(!/^[^\\s@]+@[^\\s@]+\\.[^\\s@]+$/.test(email)||email.length>254){showAdminMessage('Informe um endereço de e-mail válido.','error');return;}
 const btn=$('adminGrantSubmit');btn.disabled=true;btn.textContent='Concedendo…';
 try{
  const data=await callAdmin('grant_admin',{email});
  $('adminGrantForm').reset();
  showAdminMessage(data?.message||'Autorização administrativa registrada.');
  await renderAdminMembers();
 }catch(error){showAdminMessage(translateAuthError(error),'error');}
 finally{btn.disabled=false;btn.textContent='Conceder acesso administrativo';}
}

"""
if html.count(handler_anchor) != 1:
    raise SystemExit("Não foi possível localizar os handlers administrativos.")
html = html.replace(handler_anchor, handler + handler_anchor, 1)

listener = "$('adminInviteForm').addEventListener('submit',inviteAdminMember);"
if html.count(listener) != 1:
    raise SystemExit("Não foi possível localizar os eventos do painel.")
html = html.replace(listener, listener + "\n  $('adminGrantForm').addEventListener('submit',grantAdminAccess);", 1)

signout = "const adminNav=$('adminNav');if(adminNav)adminNav.style.display='none';"
if signout in html:
    html = html.replace(signout, signout + "\n    const adminGrantCard=$('adminGrantCard');if(adminGrantCard)adminGrantCard.style.display='none';", 1)

for token in ['id="adminGrantForm"', "callAdmin('grant_admin',{email})", "grantAdminAccess(event)"]:
    if token not in html:
        raise SystemExit("Validação falhou: " + token)

path.write_text(html, encoding="utf-8")
print("Controle de concessão administrativa instalado.")
