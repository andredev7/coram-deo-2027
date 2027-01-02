from pathlib import Path
import re, sys

p = Path(sys.argv[1])
h = p.read_text(encoding="utf-8")

start = h.find('<div class="auth-gate" id="authGate"')
end = h.find('<script src="supabase-config.js"></script>', start)
if start < 0 or end < 0:
    raise SystemExit("Não encontrei o bloco de autenticação.")

auth = """<style>html:not(.coram-auth-ready) #authGate{display:none!important}</style>\n<div class="auth-gate" id="authGate" role="dialog" aria-modal="true" aria-labelledby="authTitle">
  <div class="auth-panel">
    <div class="auth-brand"><img src="assets/coram-deo-logo.webp" alt=""><span>CORAM DEO CHURCH<br>PLANO DE LEITURA · 2027</span></div>
    <h2 id="authTitle">Vamos caminhar juntos?</h2>
    <p id="authSubtitle">Digite seu nome para entrar no plano bíblico e aparecer na comunidade.</p>
    <form id="authForm">
      <div id="authNameWrap"><label for="authName">Seu nome</label><input id="authName" type="text" autocomplete="name" maxlength="70" required placeholder="Como podemos chamar você?"></div>
      <div id="authEmailWrap" style="display:none"><label id="authEmailLabel" for="authEmail">Seu e-mail</label><input id="authEmail" type="email" autocomplete="email" maxlength="254" placeholder="voce@email.com"></div>
      <div id="authPasswordWrap" style="display:none"><label for="authPassword">Senha</label><input id="authPassword" type="password" autocomplete="current-password" minlength="8" placeholder="Sua senha"></div>
      <div id="authPasswordConfirmWrap" style="display:none"><label for="authPasswordConfirm">Confirmar senha</label><input id="authPasswordConfirm" type="password" autocomplete="new-password" minlength="8" placeholder="Digite a senha novamente"></div>
      <button class="auth-action" id="authSubmit" type="submit" disabled>Carregando acesso…</button>
    </form>
    <button class="auth-forgot" id="authMemberLogin" type="button">Já tenho conta</button>
    <button class="auth-forgot" id="authMemberSignup" type="button" style="display:none">Ainda não tenho conta · Criar cadastro</button>
    <button class="auth-forgot" id="authFirstAdmin" type="button" style="display:none">Primeiro acesso ADM? Criar acesso</button>
    <button class="auth-forgot" id="authForgot" type="button" style="display:none">Esqueci minha senha</button>
    <div class="auth-message" id="authMessage" role="status" aria-live="polite"></div>
    <div class="install-note">Participantes e administradores entram por “Já tenho conta”, usando o e-mail e a senha cadastrados.</div>
  </div>
</div>

"""
h = h[:start] + auth + h[end:]

# Clarify persistence for name-only member profiles.
h = h.replace(
    'Seu progresso fica salvo na sua conta e sincronizado nos aparelhos em que você entrar.',
    'Para participantes que entram só com nome, o perfil fica salvo neste navegador. Se trocar de aparelho ou apagar os dados, o acesso não poderá ser recuperado só pelo nome. O acesso ADM usa e-mail e senha.'
)

profile_anchor = '<p class="account-note" id="accountEmail"></p>'
profile_controls = profile_anchor + """
<button class="profile-save" id="adminConnectBtn" type="button" style="display:none">Vincular este perfil ao acesso ADM</button>
<button class="profile-save" id="logoutBtn" type="button" style="display:none;margin-top:8px">Sair da conta</button>"""
if profile_anchor not in h:
    raise SystemExit("Não encontrei o local dos controles do perfil.")
h = h.replace(profile_anchor, profile_controls, 1)

admin_intro = '<div class="admin-intro"><h3>Gestão da comunidade</h3><p>Convide pessoas por e-mail, ajuste nomes e remova contas quando necessário. As alterações são protegidas no banco de dados.</p></div>'
h = h.replace(admin_intro, '<div class="admin-intro"><h3>Gestão da comunidade</h3><p>Os participantes entram usando somente o nome. Aqui você pode conferir a lista, corrigir nomes e remover acessos. Cada nome é exclusivo.</p></div><div class="admin-message" id="adminMessage" role="status" aria-live="polite"></div>', 1)
invite_start = h.find('<div class="admin-invite-card">')
members_head = h.find('<div class="admin-members-head">', invite_start)
if invite_start >= 0 and members_head > invite_start:
    h = h[:invite_start] + '<div class="admin-note">Não é necessário enviar convites. Cada pessoa entra pelo aplicativo usando um nome ainda não cadastrado.</div>\n  ' + h[members_head:]

css = """
.auth-switch,.auth-forgot{display:block;width:100%;margin:6px 0 0;border:0;background:transparent;color:#782532;font-size:11px;font-weight:800;padding:8px;cursor:pointer}
.auth-switch:hover,.auth-forgot:hover{text-decoration:underline}
.admin-note{padding:14px 16px;margin:16px 0 20px;border-radius:12px;background:#f8f3ed;color:#766865;font-size:11px;line-height:1.5}
"""
if '</style>' not in h:
    raise SystemExit("Não encontrei o fechamento do CSS.")
h = h.replace('</style>', css + '\n</style>', 1)

new_mode = """function setAuthMode(mode='member_signup'){
 authMode=mode;hideAuthMessage();
 const member=mode==='member',admin=mode==='admin',signup=mode==='admin_signup',link=mode==='admin_link',finish=mode==='admin_finish';
 const showName=member,showEmail=admin||signup||link,showPassword=admin||signup||finish;
 $('authTitle').textContent=member?'Vamos caminhar juntos?':link?'Ativar acesso administrativo.':finish?'Defina sua senha.':signup?'Primeiro acesso administrativo.':'Acesso administrativo.';
 $('authSubtitle').textContent=member?'Digite seu nome para entrar no plano bíblico e aparecer na comunidade.':link?'Este perfil será vinculado ao e-mail administrativo. Seu histórico será preservado.':finish?'Confirme uma senha para usar seu acesso administrativo em outros aparelhos.':signup?'Crie o acesso inicial usando somente o e-mail autorizado.':'Entre com o e-mail e a senha do administrador.';
 $('authNameWrap').style.display=showName?'block':'none';$('authName').required=showName;
 $('authEmailWrap').style.display=showEmail?'block':'none';$('authEmail').required=showEmail;$('authEmail').readOnly=false;
 $('authPasswordWrap').style.display=showPassword?'block':'none';$('authPassword').required=showPassword;
 $('authSubmit').textContent=member?'Entrar no plano':link?'Enviar confirmação':finish?'Salvar senha':signup?'Criar acesso ADM':'Entrar como ADM';
 const firstAdmin=$('authFirstAdmin');if(firstAdmin)firstAdmin.style.display='none';
 $('authForgot').style.display=admin?'block':'none';
 $('authPassword').autocomplete=signup||finish?'new-password':'current-password';
 $('authPassword').placeholder=signup||finish?'Crie uma senha com pelo menos 8 caracteres':'Sua senha';
 if(admin||signup||link){$('authEmail').value='';$('authEmail').readOnly=false;}
 else{$('authEmail').readOnly=false;if(member)$('authEmail').value='';}
}"""
h, n = re.subn(r'function setAuthMode\(.*?\n\}', lambda _: new_mode, h, count=1, flags=re.S)
if n != 1:
    raise SystemExit("Não consegui substituir setAuthMode().")

new_load = """async function loadAccount(user){
 currentUser=user;
 const {data:profile,error:profileError}=await supabase.from('profiles').select('id,full_name,created_at,is_admin').eq('id',user.id).maybeSingle();
 if(profileError){showAuthGate('Não foi possível carregar seu perfil: '+profileError.message,'error');return;}
 if(!profile){showAuthGate('O perfil não foi criado corretamente. Tente novamente ou fale com o administrador.','error');return;}
 if(user?.is_anonymous!==true&&profile.is_admin!==true){
  await supabase.auth.signOut({scope:'local'});
  currentUser=null;currentProfile=null;
  setAuthMode('member');showAuthGate('Esse acesso não está autorizado como administrador. Os demais participantes entram somente com nome.','error');return;
 }
 if(profile.is_admin===true&&user.user_metadata?.coram_password_pending===true){
  currentProfile=profile;$('authEmail').value=user.email||'';
  setAuthMode('admin_finish');showAuthGate('Confirmação recebida. Agora crie sua senha administrativa.','success');return;
 }
 currentProfile=profile;
 const {data:rows,error}=await supabase.from('reading_completions').select('reading_date').eq('user_id',user.id).order('reading_date');
 if(error){showAuthGate('Não foi possível carregar seu progresso: '+error.message,'error');return;}
 done=(rows||[]).map(r=>r.reading_date);await refreshOwnBadges();
 $('name').value=currentProfile.full_name||'';
 $('accountEmail').textContent=(currentUser.email||'Acesso pelo nome')+(currentProfile.is_admin?' · Administrador':'');
 const adminNav=$('adminNav');if(adminNav)adminNav.style.display=currentProfile.is_admin?'flex':'none';
 const adminConnect=$('adminConnectBtn');if(adminConnect)adminConnect.style.display=user.is_anonymous===true?'block':'none';
 const logout=$('logoutBtn');if(logout)logout.style.display=currentProfile.is_admin?'block':'none';
 hideAuthGate();renderHome();renderMonth();renderStats();await renderCommunity();
 if(currentProfile.is_admin)await renderAdminMembers();
}
"""
h, n = re.subn(r'async function loadAccount\(user\)\s*\{.*?(?=async function authSubmit\()', lambda _: new_load, h, count=1, flags=re.S)
if n != 1:
    raise SystemExit("Não consegui substituir loadAccount().")

new_auth = r"""
function translateAuthError(error){
 const raw=String(error?.message||error||'').trim();
 const code=String(error?.code||'').toLowerCase();
 const rules=[
  [/invalid login credentials|invalid credentials/i,'E-mail ou senha incorretos. Confira os dados e tente novamente.'],
  [/email not confirmed/i,'Seu e-mail ainda não foi confirmado. Abra a mensagem enviada e confirme o endereço.'],
  [/user already registered|email.*already.*registered|already exists/i,'Não foi possível usar esse endereço. Confira os dados ou tente outro e-mail.'],
  [/password should be at least|weak password|password.*too short/i,'A senha precisa ter pelo menos 8 caracteres e ser mais difícil de adivinhar.'],
  [/same password/i,'Escolha uma senha diferente da senha atual.'],
  [/rate limit|too many requests/i,'Muitas tentativas em pouco tempo. Aguarde alguns minutos e tente novamente.'],
  [/network|fetch failed|failed to fetch/i,'Não foi possível conectar ao serviço. Verifique sua internet e tente novamente.'],
  [/expired|otp.*expired|token.*expired/i,'Este link expirou ou já foi utilizado. Solicite um novo e-mail.'],
  [/invalid.*otp|otp.*invalid|token.*invalid/i,'Este link não é válido ou já foi utilizado. Solicite um novo e-mail.']
 ];
 for(const [pattern,message] of rules)if(pattern.test(raw))return message;
 if(code==='over_email_send_rate_limit')return 'Muitos e-mails foram solicitados em pouco tempo. Aguarde e tente novamente.';
 if(code==='weak_password')return 'A senha escolhida é muito fácil. Escolha outra com pelo menos 8 caracteres.';
 return 'Não foi possível concluir a solicitação. Confira os dados e tente novamente.';
}
function normalizeMemberName(value){return value.normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase().replace(/\s+/g,' ').trim();}

function isValidEmailAddress(value){
 const email=String(value||'').trim();
 if(email.length>254||/\s/.test(email))return false;
 const parts=email.split('@');if(parts.length!==2)return false;
 const [local,domain]=parts;
 if(!local||local.length>64||local.startsWith('.')||local.endsWith('.')||local.includes('..'))return false;
 if(!/^[A-Z0-9.!#$%&'*+/=?^`{|}~-]+$/i.test(local))return false;
 if(!domain||domain.length>253||domain.startsWith('.')||domain.endsWith('.')||domain.includes('..'))return false;
 const labels=domain.split('.');
 if(labels.length<2||labels.some(label=>label.length<1||label.length>63||! /^[A-Z0-9](?:[A-Z0-9-]*[A-Z0-9])?$/i.test(label)))return false;
 return /^[A-Z]{2,}$/i.test(labels[labels.length-1]);
}

async function authSubmit(e){
 e.preventDefault();if(busy)return;
 if(!supabase){showAuthMessage('O serviço de acesso ainda não iniciou. Atualize a página e tente novamente.','error');return;}
 const email=$('authEmail').value.trim().toLowerCase(),password=$('authPassword').value,fullName=$('authName').value.trim();
 const emailRequired=['admin','admin_signup','admin_link'].includes(authMode);
 if(emailRequired&&!isValidEmailAddress(email)){
  showAuthMessage('Digite um e-mail válido, como nome@dominio.com. Confira se não há espaços ou erros de digitação.','error');return;
 }
 if(['member','member_signup'].includes(authMode)){
  if(fullName.length<2||fullName.length>70){showAuthMessage('Digite seu nome completo (2 a 70 caracteres).','error');return;}
  if(normalizeMemberName(fullName)==='andre takeo'){showAuthMessage('Esse nome é reservado ao administrador. Escolha outro nome.','error');return;}
 }
 if(authMode==='member_signup'&&password!==$('authPasswordConfirm').value){showAuthMessage('As senhas não coincidem. Confira os dois campos.','error');return;}else{
  
  if(authMode!=='admin_link'&&password.length<8){showAuthMessage('A senha precisa ter pelo menos 8 caracteres.','error');return;}
 }
 busy=true;$('authSubmit').disabled=true;hideAuthMessage();
 $('authSubmit').textContent=authMode==='member'?'Entrando…':'Verificando…';
 try{
  if(authMode==='member'){
   const {data,error}=await supabase.auth.signInAnonymously({options:{data:{full_name:fullName}}});
   if(error)throw error;
   if(data.user)await loadAccount(data.user);
  }else if(authMode==='admin'){
   const {data,error}=await supabase.auth.signInWithPassword({email,password});
   if(error)throw error;
   if(data.user)await loadAccount(data.user);
  }else if(authMode==='admin_signup'){
   const {data,error}=await supabase.auth.signUp({
    email,password,
    options:{data:{full_name:'André Takeo',coram_password_pending:false},emailRedirectTo:window.location.origin+window.location.pathname}
   });
   if(error)throw error;
   if(data.session&&data.user)await loadAccount(data.user);
   else{setAuthMode('admin');showAuthMessage('Enviamos a confirmação para ''+email+''. Abra o e-mail e confirme o endereço. Depois volte aqui e entre com a senha que acabou de criar.','success');}
  }else if(authMode==='admin_link'){
   if(currentUser?.is_anonymous!==true)throw new Error('Para vincular o acesso ADM, abra esta opção dentro do perfil que deseja manter.');
   const metadata={...(currentUser.user_metadata||{}),full_name:'André Takeo',coram_password_pending:true,coram_pending_email:email};
   const {data,error}=await supabase.auth.updateUser({email,data:metadata});
   if(error)throw error;
   currentUser=data.user||currentUser;
   showAuthMessage('Enviamos uma confirmação para ''+email+''. Abra o e-mail neste mesmo aparelho e confirme. Seu ID, leituras e medalhas serão preservados. Depois da confirmação, você definirá a senha.','success');
  }else if(authMode==='admin_finish'){
   if(!currentUser)throw new Error('A sessão de confirmação não está disponível. Abra novamente o link recebido por e-mail.');
   const metadata={...(currentUser.user_metadata||{}),coram_password_pending:false,coram_pending_email:''};
   const {data,error}=await supabase.auth.updateUser({password,data:metadata});
   if(error)throw error;
   await loadAccount(data.user||currentUser);
  }
 }catch(err){
  const message=err?.message||'Não foi possível concluir. Tente novamente.';
  if(['member','member_signup'].includes(authMode)&&/duplicate key|unique constraint|profiles_normalized_name_uidx|database error saving new user/i.test(message)){
   showAuthMessage('Esse nome já está em uso. Para manter os nomes exclusivos, escolha outro nome ou sobrenome.','error');
  }else if(authMode==='member'&&/reserved|reservado/i.test(message)){
   showAuthMessage('Esse nome é reservado ao administrador. Escolha outro nome.','error');
  }else if(/invalid login credentials/i.test(message)){
   showAuthMessage('E-mail ou senha incorretos. Confira os dados e tente novamente.','error');
  }else if(/email not confirmed/i.test(message)){
   showAuthMessage('Confirme o e-mail administrativo antes de entrar.','error');
  }else if(/email_exists|already registered/i.test(message)){
   showAuthMessage('Não foi possível usar esse endereço. Confira os dados ou tente outro e-mail.','error');
  }else showAuthMessage(translateAuthError(err),'error');
 }finally{
  $('authSubmit').disabled=false;
  $('authSubmit').textContent=authMode==='member'?'Entrar no plano':authMode==='admin_link'?'Enviar confirmação':authMode==='admin_finish'?'Salvar senha':authMode==='admin_signup'?'Criar acesso ADM':'Entrar como ADM';
  busy=false;
 }
}

async function requestPasswordReset(){
 const email=$('authEmail').value.trim().toLowerCase();
 if(!isValidEmailAddress(email)){showAuthMessage('Digite um e-mail válido, como nome@dominio.com.','error');return;}
 const {error}=await supabase.auth.resetPasswordForEmail(email,{redirectTo:window.location.origin+window.location.pathname});
 if(error)showAuthMessage(translateAuthError(error),'error');
 else showAuthMessage('Enviamos um link de recuperação para o e-mail administrativo.','success');
}

function showAdminMessage(message,type='success'){const box=$('adminMessage');if(!box){console.error('Área de mensagens administrativas não encontrada:',message);return;}box.textContent=message;box.className='admin-message show '+type;}
async function callAdmin(action,payload={}){
 const {data,error}=await supabase.functions.invoke('admin-invite-member',{body:{action,...payload}});
 if(error){let detail=error.message;try{const body=await error.context.json();detail=body.error||detail;}catch{}throw new Error(detail);}
 if(data?.error)throw new Error(data.error);
 return data;
}
async function renderAdminMembers(){
 if(currentProfile?.is_admin!==true)return;
 const host=$('adminMemberList');if(!host)return;
 host.innerHTML='<div class="admin-empty">Carregando membros…</div>';
 let result;
 try{result=await callAdmin('list');}catch(error){host.innerHTML='<div class="admin-empty">Não foi possível carregar os membros: '+escapeHTML(error.message)+'</div>';return;}
 const members=result?.members||[];$('adminMemberCount').textContent=members.length+' '+(members.length===1?'membro':'membros');
 if(!members.length){host.innerHTML='<div class="admin-empty">Nenhum membro cadastrado ainda.</div>';return;}
 host.innerHTML=members.map(m=>{
  const self=m.member_id===currentUser.id,admin=m.is_admin===true,days=Number(m.completed_days||0);
  const joined=m.created_at?new Date(m.created_at).toLocaleDateString('pt-BR'):'—';
  const open='<article class="admin-member"><div><strong>'+escapeHTML(m.full_name||'Membro')+'</strong><p>'+(m.email?escapeHTML(m.email):(admin?'Acesso administrativo':'Acesso pelo nome'))+'</p><small>'+days+' '+(days===1?'dia concluído':'dias concluídos')+' · cadastro em '+joined+(admin?' · Administrador':'')+(self?' · Você':'')+'</small></div><div class="admin-member-actions">';
  const edit='<button type="button" class="admin-secondary" data-admin-edit="'+m.member_id+'" '+(admin&&!self?'disabled':'')+'>Editar nome</button>';
  const remove=!admin&&!self?'<button type="button" class="admin-danger" data-admin-remove="'+m.member_id+'">Remover</button>':'';
  return open+edit+remove+'</div></article>';
 }).join('');
 host.querySelectorAll('[data-admin-edit]').forEach(btn=>btn.addEventListener('click',async()=>{
  const member=members.find(m=>m.member_id===btn.dataset.adminEdit);if(!member)return;
  const next=prompt('Novo nome do membro:',member.full_name||'');if(next===null)return;
  const name=next.trim();if(name.length<2||name.length>70){showAdminMessage('O nome precisa ter entre 2 e 70 caracteres.','error');return;}
  try{await callAdmin('rename',{member_id:member.member_id,full_name:name});}
  catch(error){showAdminMessage(/unique|duplicate/i.test(error.message)?'Esse nome já está sendo usado por outro membro.':error.message,'error');return;}
  showAdminMessage('Nome atualizado com sucesso.');await renderAdminMembers();await renderCommunity();
 }));
 host.querySelectorAll('[data-admin-remove]').forEach(btn=>btn.addEventListener('click',async()=>{
  const member=members.find(m=>m.member_id===btn.dataset.adminRemove);if(!member)return;
  if(!confirm('Remover '+member.full_name+'? O acesso, perfil, progresso e medalhas desta conta serão apagados. Esta ação não pode ser desfeita.'))return;
  try{await callAdmin('remove',{member_id:member.member_id});}
  catch(error){showAdminMessage(error.message,'error');return;}
  showAdminMessage('Membro removido. O perfil e o progresso também foram excluídos.');await renderAdminMembers();await renderCommunity();
 }));
}
"""
h, n = re.subn(r'async function authSubmit\(e\)\s*\{.*?(?=async function startApp\()', lambda _: new_auth, h, count=1, flags=re.S)
if n != 1:
    raise SystemExit("Não consegui substituir o fluxo de autenticação/admin.")

new_start = r"""async function startApp(){
 try{
  DATA.forEach(item=>{const option=document.createElement('option');option.value=item.date;option.textContent=fmt(item.date);$('datepick').append(option);});
  $('datepick').value=selected;
  $('datepick').onchange=event=>{selected=event.target.value;selectedManually=true;month=monthForDate(selected);renderHome();renderMonth();};
  const refreshBrazilDay=()=>{
   const today=brazilTodayISO();if(today!==observedBrazilDate){observedBrazilDate=today;selectedManually=false;}
   if(!selectedManually){const next=planDateForToday();if(next!==selected){selected=next;month=monthForDate(selected);$('datepick').value=selected;renderHome();renderMonth();}}
  };
  refreshBrazilDay();
  if(!window.coramDayTicker){window.coramDayTicker=setInterval(refreshBrazilDay,60000);document.addEventListener('visibilitychange',()=>{if(!document.hidden)refreshBrazilDay();});}
  const homeProgress=$('homeProgress');
  if(homeProgress){const openHistory=()=>{tab('profile');setTimeout(()=>$('readinghistory')?.scrollIntoView({behavior:'smooth',block:'start'}),80);};homeProgress.addEventListener('click',openHistory);homeProgress.addEventListener('keydown',event=>{if(event.key==='Enter'||event.key===' '){event.preventDefault();openHistory();}});}
  document.querySelectorAll('.nav button').forEach(button=>button.onclick=()=>tab(button.dataset.tab));
  const authForm=$('authForm');if(!authForm)throw new Error('O formulário de acesso não foi encontrado.');
  authForm.noValidate=true;
  authForm.addEventListener('submit',authSubmit);
  const authGate=$('authGate');
  if(authGate&&!authGate.dataset.outsideDismissBound){
   authGate.dataset.outsideDismissBound='true';
   authGate.addEventListener('click',event=>{
    if(event.target!==authGate||authMode!=='member_link'||busy)return;
    hideAuthGate();
    setAuthMode('member_signup');
   });
  }
  const memberSignupButton=$('authMemberSignup');if(memberSignupButton)memberSignupButton.addEventListener('click',()=>setAuthMode('member_signup'));
  const memberLoginButton=$('authMemberLogin');if(memberLoginButton)memberLoginButton.addEventListener('click',()=>setAuthMode('member_login'));
  const firstAdmin=$('authFirstAdmin');if(firstAdmin)firstAdmin.addEventListener('click',()=>setAuthMode('admin_signup'));
  const forgot=$('authForgot');if(forgot)forgot.addEventListener('click',requestPasswordReset);
  const connectAdmin=$('adminConnectBtn');if(connectAdmin)connectAdmin.addEventListener('click',()=>{setAuthMode('admin_link');showAuthGate();});
  const logout=$('logoutBtn');if(logout)logout.addEventListener('click',async()=>{
   const anonymous=currentUser?.is_anonymous===true;
   const message=anonymous
    ?'Este perfil ainda não tem e-mail vinculado. Se você sair, não conseguirá recuperar suas leituras apenas digitando seu nome em outro acesso. Recomendamos cancelar, vincular um e-mail em Meu perfil e depois sair. Deseja sair mesmo assim?'
    :'Deseja sair desta conta neste aparelho? Você poderá entrar novamente com seu e-mail e senha.';
   if(!confirm(message))return;
   logout.disabled=true;
   try{
    const {error}=await supabase.auth.signOut({scope:'local'});
    if(error)throw error;
   }catch(error){
    alert('Não foi possível sair da conta: '+(error?.message||'Tente novamente.'));
   }finally{logout.disabled=false;}
  });
  const saveProfile=$('saveprofile');if(saveProfile)saveProfile.onclick=async()=>{
   if(!currentUser)return;
   const name=$('name').value.trim();if(name.length<2||name.length>70){alert('Informe um nome entre 2 e 70 caracteres.');return;}
   const normalized=normalizeMemberName(name);
   if(normalized==='andre takeo'&&currentProfile?.is_admin!==true){alert('Esse nome é reservado ao administrador.');return;}
   if(currentProfile?.is_admin===true&&normalized!=='andre takeo'){alert('O nome administrativo é fixo: André Takeo.');return;}
   const {data,error}=await supabase.from('profiles').update({full_name:name}).eq('id',currentUser.id).select('id,full_name,created_at,is_admin').single();
   if(error){alert(/unique|duplicate/i.test(error.message)?'Esse nome já está sendo usado por outro membro.':error.message);return;}
   currentProfile=data;$('name').value=data.full_name;renderStats();await renderCommunity();
   saveProfile.textContent='Perfil salvo ✓';setTimeout(()=>saveProfile.textContent='Salvar meu perfil',1800);
  };
  setAuthMode('member_signup');
  const config=window.CORAM_SUPABASE_CONFIG||{};
  if(!config.url||!config.anonKey)throw new Error('O serviço de acesso ainda não está configurado.');
  await window.CORAM_SUPABASE_SDK_READY;
  if(!window.coramSupabaseSDK?.createClient)throw new Error('A biblioteca de autenticação não foi carregada.');
  const recoveryQuery=new URLSearchParams(window.location.search);const recoveryHash=new URLSearchParams((window.location.hash||'').replace(/^#/,''));
  if(recoveryQuery.get('flow')==='recovery'||recoveryQuery.get('type')==='recovery'||recoveryHash.get('type')==='recovery')window.coramPasswordRecoveryPending=true;
  supabase=window.coramSupabaseSDK.createClient(config.url,config.anonKey,{auth:{persistSession:true,autoRefreshToken:true,detectSessionInUrl:true}});
  $('authSubmit').disabled=false;
  supabase.auth.onAuthStateChange((event,session)=>{
   if(event==='PASSWORD_RECOVERY'){
    window.coramPasswordRecoveryPending=true;currentUser=session?.user||currentUser;
    setAuthMode(session?.user?.user_metadata?.coram_password_pending===true?'admin_finish':'member_finish');showAuthGate('Defina uma nova senha para concluir a recuperação do acesso.','success');
   }
   if(event==='SIGNED_OUT'){
    currentUser=null;currentProfile=null;done=[];earnedBadgeCodes=[];
    const adminNav=$('adminNav');if(adminNav)adminNav.style.display='none';
    setAuthMode('member_signup');showAuthGate();
   }
  });
  const {data,error}=await supabase.auth.getSession();if(error)throw error;
  if(data?.session?.user)await loadAccount(data.session.user);else{setAuthMode('member_signup');showAuthGate();}
  // Keep the auth gate hidden until the existing session and all account data are ready.
  document.documentElement.classList.add('coram-auth-ready');
 }catch(error){
  const submit=$('authSubmit');if(submit)submit.disabled=true;
  document.documentElement.classList.add('coram-auth-ready');console.error('Falha ao iniciar Plano Bíblico Coram Deo:',error);
  showAuthGate('Não foi possível iniciar o acesso. Atualize a página e tente novamente. Detalhe: '+(error?.message||'erro desconhecido'),'error');
 }
}
startApp();"""
h, n = re.subn(r'async function startApp\(\)\s*\{.*?\n\}\s*\nstartApp\(\);', lambda _: new_start, h, count=1, flags=re.S)
if n != 1:
    raise SystemExit("Não consegui corrigir a inicialização do aplicativo.")


# Recovery for member accounts: convert the current anonymous account in place.
h = h.replace(
    '<button class="auth-switch" id="authSwitch" type="button">Acesso administrativo</button>',
    '<button class="auth-switch" id="authSwitch" type="button">Acesso administrativo</button>\n    <button class="auth-forgot" id="authMemberLogin" type="button">Já tenho conta</button>'
)
h = h.replace(
    'Vincular este perfil ao acesso ADM',
    'Vincular e-mail para recuperar meu progresso'
)
h = h.replace(
    'Os nomes são exclusivos: se alguém já estiver usando um nome, será necessário escolher outro. Seu perfil e seu progresso ficam salvos neste navegador.',
    'Entre com seu nome para começar. No seu perfil, você pode vincular um e-mail e criar uma senha para recuperar suas leituras em outro aparelho.'
)

final_mode = r"""function setAuthMode(mode='member_signup'){
 authMode=mode;hideAuthMessage();
 const member=mode==='member',signup=mode==='member_signup',memberLogin=mode==='member_login',memberLink=mode==='member_link';
 const admin=mode==='admin',adminSignup=mode==='admin_signup';
 const memberFinish=mode==='member_finish',adminFinish=mode==='admin_finish';
 const showName=member||signup;
 const showEmail=signup||memberLogin||memberLink||admin||adminSignup;
 const showPassword=signup||memberLogin||admin||adminSignup||memberFinish||adminFinish;
 const showConfirm=signup;
 $('authTitle').textContent=member?'Vamos caminhar juntos?':signup?'Crie sua conta.':memberLogin?'Entre na sua conta.':memberLink?'Proteja seu progresso.':memberFinish?'Crie sua senha.':adminFinish?'Defina sua senha.':adminSignup?'Primeiro acesso administrativo.':'Acesso administrativo.';
 $('authSubtitle').textContent=member?'Digite seu nome para entrar no plano bíblico e aparecer na comunidade.':signup?'Cadastre nome, e-mail e senha. Confirme seu e-mail para ativar a conta.':memberLogin?'Entre com o e-mail e a senha da sua conta.':memberLink?'Vincule um e-mail ao perfil atual para preservar suas leituras.':memberFinish?'Seu e-mail foi confirmado. Crie uma senha para entrar em outros aparelhos.':adminFinish?'Defina uma nova senha para concluir o acesso administrativo.':adminSignup?'Crie o acesso administrativo autorizado.':'Entre com o e-mail e a senha do administrador.';
 $('authNameWrap').style.display=showName?'block':'none';$('authName').required=showName;
 $('authEmailWrap').style.display=showEmail?'block':'none';$('authEmail').required=showEmail;$('authEmail').readOnly=false;
 const emailLabel=$('authEmailLabel');if(emailLabel)emailLabel.textContent=signup||memberLink?'Seu e-mail':memberLogin?'E-mail da sua conta':'E-mail administrativo';
 $('authEmail').placeholder=signup||memberLink||memberLogin?'voce@email.com':'E-mail do administrador';
 $('authPasswordWrap').style.display=showPassword?'block':'none';$('authPassword').required=showPassword;
 $('authPasswordConfirmWrap').style.display=showConfirm?'block':'none';$('authPasswordConfirm').required=showConfirm;
 $('authSubmit').textContent=member?'Entrar no plano':signup?'Criar minha conta':memberLogin||admin?'Entrar':memberLink?'Enviar confirmação':memberFinish||adminFinish?'Salvar senha':'Criar acesso ADM';
 const memberLoginButton=$('authMemberLogin');if(memberLoginButton)memberLoginButton.style.display=signup?'block':'none';
 const signupButton=$('authMemberSignup');if(signupButton)signupButton.style.display=memberLogin?'block':'none';
 const firstAdmin=$('authFirstAdmin');if(firstAdmin)firstAdmin.style.display='none';
 $('authForgot').style.display=(memberLogin||admin)?'block':'none';
 $('authPassword').autocomplete=signup||adminSignup||memberFinish||adminFinish?'new-password':'current-password';
 $('authPassword').placeholder=signup||adminSignup||memberFinish||adminFinish?'Crie uma senha com pelo menos 8 caracteres':'Sua senha';
 $('authPasswordConfirm').value='';
 if(showEmail&&mode!=='member_login')$('authEmail').value=mode==='member_link'?'':$('authEmail').value;
 if(!showEmail)$('authEmail').readOnly=false;
}"""

h, n = re.subn(r'function setAuthMode\(.*?\n\}', lambda _: final_mode, h, count=1, flags=re.S)
if n != 1: raise SystemExit("Não consegui instalar os modos de acesso com e-mail.")

final_load = r"""async function loadAccount(user){
 currentUser=user;
 if(user?.user_metadata?.coram_member_password_pending===true && user.email && user.is_anonymous===true){
  const refreshed=await supabase.auth.refreshSession();
  if(refreshed?.data?.session?.user)user=refreshed.data.session.user;
  currentUser=user;
 }
 const {data:profile,error:profileError}=await supabase.from('profiles').select('id,full_name,created_at,is_admin').eq('id',user.id).maybeSingle();
 if(profileError){showAuthGate('Não foi possível carregar seu perfil: '+profileError.message,'error');return;}
 if(!profile){showAuthGate('O perfil não foi criado corretamente. Fale com o administrador da igreja.','error');return;}
 currentProfile=profile;
 if(window.coramPasswordRecoveryPending){
  $('authEmail').value=user.email||'';
  setAuthMode(profile.is_admin===true?'admin_finish':'member_finish');
  showAuthGate('Defina uma nova senha para concluir a recuperação do acesso.','success');
  return;
 }
 if(profile.is_admin===true&&user.user_metadata?.coram_password_pending===true){
  $('authEmail').value=user.email||'';
  setAuthMode('admin_finish');showAuthGate('Confirmação recebida. Agora defina sua senha administrativa.','success');return;
 }
 if(profile.is_admin!==true&&user.user_metadata?.coram_member_password_pending===true&&user.is_anonymous!==true){
  $('authEmail').value=user.email||'';
  setAuthMode('member_finish');showAuthGate('E-mail confirmado! Agora crie uma senha para recuperar seu progresso em outros aparelhos.','success');return;
 }
 const {data:rows,error}=await supabase.from('reading_completions').select('reading_date').eq('user_id',user.id).order('reading_date');
 if(error){showAuthGate('Não foi possível carregar seu progresso: '+error.message,'error');return;}
 done=(rows||[]).map(r=>r.reading_date);await refreshOwnBadges();
 $('name').value=currentProfile.full_name||'';
 const pendingEmail=user.user_metadata?.coram_member_pending_email||'';
 $('accountEmail').textContent=(user.email|| (pendingEmail?'Confirmação enviada para '+pendingEmail:'Acesso neste aparelho · sem e-mail vinculado'))+(profile.is_admin?' · Administrador':user.is_anonymous===false?' · Conta recuperável':'');
 const adminNav=$('adminNav');if(adminNav)adminNav.style.display=profile.is_admin?'flex':'none';
 const linkButton=$('adminConnectBtn');
 if(linkButton){
  linkButton.style.display=user.is_anonymous===true?'block':'none';
  linkButton.textContent=pendingEmail?'Reenviar confirmação de e-mail':'Vincular e-mail para recuperar meu progresso';
 }
 const logout=$('logoutBtn');if(logout)logout.style.display='block';
 hideAuthGate();renderHome();renderMonth();renderStats();await renderCommunity();
 if(profile.is_admin)await renderAdminMembers();
}
"""
h, n = re.subn(r'async function loadAccount\(user\)\s*\{.*?(?=async function authSubmit\()', lambda _: final_load, h, count=1, flags=re.S)
if n != 1: raise SystemExit("Não consegui atualizar a abertura das contas e o carregamento do progresso.")

final_auth = r"""
function normalizeMemberName(value){return value.normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase().replace(/\s+/g,' ').trim();}
function isValidEmailAddress(value){
 const email=String(value||'').trim();
 if(!email||email.length>254||/\s/.test(email))return false;
 const parts=email.split('@');if(parts.length!==2)return false;
 const [local,domain]=parts;
 if(!local||local.length>64||local.startsWith('.')||local.endsWith('.')||local.includes('..'))return false;
 if(!/^[A-Z0-9.!#$%&'*+/=?^_{|}~-]+$/i.test(local))return false;
 if(!domain||domain.length>253||domain.startsWith('.')||domain.endsWith('.')||domain.includes('..'))return false;
 const labels=domain.split('.');
 if(labels.length<2||labels.some(label=>!label||label.length>63||!/^[A-Z0-9](?:[A-Z0-9-]*[A-Z0-9])?$/i.test(label)))return false;
 return /^[A-Z]{2,63}$/i.test(labels[labels.length-1]);
}
async function domainAcceptsEmail(domain){
 const query=async(resolver,type)=>{
  const controller=new AbortController(),timeout=setTimeout(()=>controller.abort(),7000);
  try{
   const url=resolver==='cloudflare'
    ?'https://cloudflare-dns.com/dns-query?name='+encodeURIComponent(domain)+'&type='+type
    :'https://dns.google/resolve?name='+encodeURIComponent(domain)+'&type='+type;
   const response=await fetch(url,{
    headers:resolver==='cloudflare'?{accept:'application/dns-json'}:{},
    signal:controller.signal,cache:'no-store'
   });
   if(!response.ok)throw new Error('dns_unavailable');
   const result=await response.json();
   if(result.Status!==0&&result.Status!==3)throw new Error('dns_unavailable');
   return result;
  }finally{clearTimeout(timeout);}
 };
 let authoritative=false,failures=0;
 for(const resolver of ['cloudflare','google']){
  try{
   const mx=await query(resolver,'MX');
   const records=(mx.Answer||[]).filter(record=>Number(record.type)===15);
   const nullMx=records.some(record=>/^0\\s+\\.$/.test(String(record.data||'').trim()));
   if(nullMx){authoritative=true;continue;}
   const validMx=records.some(record=>{
    const match=String(record.data||'').trim().match(/^\\d+\\s+(\\S+)\\.?$/);
    const host=match?.[1]||'';
    return Boolean(host&&host!=='.');
   });
   if(validMx)return true;
   const [a,aaaa]=await Promise.all([query(resolver,'A'),query(resolver,'AAAA')]);
   authoritative=true;
   if([...(a.Answer||[]),...(aaaa.Answer||[])].some(record=>Number(record.type)===1||Number(record.type)===28))return true;
  }catch(_){failures++;}
 }
 if(authoritative&&failures===0)return false;
 throw new Error('dns_unavailable');
}
async function authSubmit(e){
 e.preventDefault();if(busy)return;
 if(!supabase){showAuthMessage('O serviço de acesso ainda não iniciou. Atualize a página e tente novamente.','error');return;}
 const email=$('authEmail').value.trim().toLowerCase(),password=$('authPassword').value,fullName=$('authName').value.trim();
 if(['member','member_signup'].includes(authMode)){
  if(fullName.length<2||fullName.length>70||!/[A-Za-zÀ-ÿ]/.test(fullName)){showAuthMessage('Digite seu nome completo (2 a 70 caracteres).','error');return;}
  if(normalizeMemberName(fullName)==='andre takeo'){showAuthMessage('Esse nome é reservado ao administrador. Escolha outro nome.','error');return;}
 }
  if(['member_login','admin'].includes(authMode)&&!isValidEmailAddress(email)){showAuthMessage('E-mail ou senha inválido.','error');return;}
  if(['member_signup','member_link','admin_signup'].includes(authMode)&&!isValidEmailAddress(email)){showAuthMessage('E-mail inválido. Confira o endereço digitado, inclusive o que vem depois do ponto.','error');return;}
if(authMode==='member_link'||authMode==='member_signup'){
 const domain=email.split('@')[1];
 try{
  if(!await domainAcceptsEmail(domain)){showAuthMessage('Esse domínio não recebe e-mails. Confira o endereço e tente novamente. Nenhuma confirmação foi enviada.','error');return;}
 }catch(_){
  showAuthMessage('Não foi possível verificar se esse domínio recebe e-mails. Confira sua conexão e tente novamente. Nenhuma confirmação foi enviada.','error');return;
 }
}
 if(['member_login','admin'].includes(authMode)&&password.length===0){showAuthMessage('E-mail ou senha inválido.','error');return;}
 if(['member_signup','member_finish','admin_finish','admin_signup'].includes(authMode)&&password.length<8){showAuthMessage('A senha precisa ter pelo menos 8 caracteres.','error');return;}
 if(authMode==='member_signup'&&password!==$('authPasswordConfirm').value){showAuthMessage('As senhas não coincidem. Confira os dois campos.','error');return;}
 busy=true;$('authSubmit').disabled=true;hideAuthMessage();
 try{
  if(authMode==='member'){
   const {data,error}=await supabase.auth.signInAnonymously({options:{data:{full_name:fullName}}});
   if(error)throw error;
   if(data.user)await loadAccount(data.user);
  }else if(authMode==='member_login'||authMode==='admin'){
   const {data,error}=await supabase.auth.signInWithPassword({email,password});
   if(error)throw error;
   if(data.user)await loadAccount(data.user);
  }else if(authMode==='member_signup'){
   const {data,error}=await supabase.functions.invoke('member-signup',{body:{email,password,full_name:fullName}});
   if(error){
    let details={};
    try{if(error.context&&typeof error.context.json==='function')details=await error.context.json();}catch(_){}
    if(details.code==='EMAIL_ALREADY_REGISTERED')throw new Error('EMAIL_ALREADY_REGISTERED');
    if(details.code==='EMAIL_CONFIRMATION_PENDING')throw new Error('EMAIL_CONFIRMATION_PENDING');
    if(details.code==='INVALID_EMAIL')throw new Error('INVALID_EMAIL');
    if(details.code==='INVALID_EMAIL_DOMAIN')throw new Error('INVALID_EMAIL_DOMAIN');
    if(details.code==='EMAIL_DOMAIN_CHECK_UNAVAILABLE')throw new Error('EMAIL_DOMAIN_CHECK_UNAVAILABLE');
    throw new Error(details.error||error.message||'Não foi possível iniciar o cadastro.');
   }
   if(data?.session?.access_token&&data?.session?.refresh_token){
    const {data:sessionData,error:sessionError}=await supabase.auth.setSession({access_token:data.session.access_token,refresh_token:data.session.refresh_token});
    if(sessionError)throw sessionError;
    if(sessionData?.user)await loadAccount(sessionData.user);
    else throw new Error('Não foi possível concluir a entrada após o cadastro.');
   }else{
    // Keep the person on a dedicated confirmation screen; do not imply the account is active yet.
    authMode='member_confirmation';
    $('authTitle').textContent='Confirme seu e-mail';
    $('authSubtitle').textContent='Seu cadastro ainda não está concluído. Falta confirmar o endereço de e-mail.';
    $('authNameWrap').style.display='none';
    $('authEmailWrap').style.display='none';
    $('authPasswordWrap').style.display='none';
    $('authPasswordConfirmWrap').style.display='none';
    $('authSubmit').style.display='none';
    $('authMemberLogin').style.display='none';
    $('authMemberSignup').style.display='none';
    $('authForgot').style.display='none';
    const message='QUASE LÁ!\n\nEnviamos um e-mail de confirmação para '+email+'.\n\n1. Abra a caixa de entrada desse e-mail.\n2. Procure a mensagem da Coram Deo e toque em “Confirmar e-mail”.\n3. Se não encontrar, confira Spam, Lixo eletrônico e Promoções.\n\nIMPORTANTE: sua conta só será ativada depois que você clicar no link de confirmação.';
    showAuthMessage(message,'success');
    const box=$('authMessage');
    if(box){
     box.style.display='block';box.style.whiteSpace='pre-line';box.style.textAlign='left';
     box.style.padding='20px';box.style.marginTop='20px';box.style.border='2px solid #9a6a28';
     box.style.background='#fff4d9';box.style.color='#593b16';box.style.fontWeight='600';
     box.style.fontSize='14px';box.style.lineHeight='1.65';box.style.borderRadius='14px';
    }
    $('authGate').scrollTop=0;
   }
  }else if(authMode==='member_link'){
   if(!currentUser||currentUser.is_anonymous!==true)throw new Error('Abra esta opção dentro do perfil que deseja manter.');
   const metadata={...(currentUser.user_metadata||{}),coram_member_password_pending:true,coram_member_pending_email:email};
   const {data,error}=await supabase.auth.updateUser({email,data:metadata},{emailRedirectTo:window.location.origin+window.location.pathname});
   if(error)throw error;
   currentUser=data.user||currentUser;
   if(currentUser.is_anonymous===false){
    setAuthMode('member_finish');$('authEmail').value=email;
    showAuthMessage('E-mail vinculado. Agora crie uma senha para entrar no mesmo perfil em outros aparelhos.','success');
   }else{
    showAuthMessage('Enviamos uma confirmação para '+email+'. Abra o link no mesmo navegador em que iniciou esta vinculação. Depois, volte ao aplicativo para criar sua senha. Suas leituras e medalhas continuam neste perfil.','success');
   }
  }else if(authMode==='member_finish'||authMode==='admin_finish'){
   if(!currentUser)throw new Error('Sua sessão de confirmação expirou. Entre novamente ou solicite outro link de recuperação.');
   const metadata={...(currentUser.user_metadata||{}),coram_member_password_pending:false,coram_member_pending_email:'',coram_password_pending:false};
   const {data,error}=await supabase.auth.updateUser({password,data:metadata});
   if(error)throw error;
   window.coramPasswordRecoveryPending=false;
   const cleanUrl=new URL(window.location.href);cleanUrl.searchParams.delete('flow');window.history.replaceState({},document.title,cleanUrl.toString());
   const refreshed=await supabase.auth.refreshSession();
   const freshUser=refreshed?.data?.session?.user||data.user||currentUser;
   currentUser=freshUser;
   await loadAccount(freshUser);
  }else if(authMode==='admin_signup'){
   const {data,error}=await supabase.auth.signUp({email,password,options:{data:{full_name:'André Takeo'},emailRedirectTo:window.location.origin+window.location.pathname}});
   if(error)throw error;
   if(data.session&&data.user)await loadAccount(data.user);
   else{setAuthMode('admin');showAuthMessage('Enviamos a confirmação para '+email+'. Depois de confirmar, entre com seu e-mail e senha.','success');}
  }
 }catch(err){
  const message=err?.message||'Não foi possível concluir. Tente novamente.';
  if(['member','member_signup'].includes(authMode)&&/duplicate key|unique constraint|profiles_normalized_name_uidx|database error saving new user/i.test(message)){
   showAuthMessage('Esse nome já está em uso. Escolha outro nome ou acrescente seu sobrenome.','error');
  }else if(message==='EMAIL_ALREADY_REGISTERED'||/email_exists|email address.*already|already registered/i.test(message)){
   showAuthMessage('Esse e-mail já está sendo utilizado. Use outro endereço ou entre na sua conta.','error');
  }else if(message==='EMAIL_CONFIRMATION_PENDING'){
   showAuthMessage('Já existe um cadastro aguardando confirmação para esse e-mail. Confira sua caixa de entrada e a pasta Spam. Nenhum novo e-mail foi enviado.','error');
  }else if(message==='INVALID_EMAIL'){
   showAuthMessage('E-mail inválido. Confira o endereço digitado. Nenhum e-mail foi enviado.','error');
  }else if(message==='INVALID_EMAIL_DOMAIN'){
   showAuthMessage('Esse domínio não recebe e-mails. Confira se o endereço foi digitado corretamente. Nenhum e-mail foi enviado.','error');
  }else if(message==='EMAIL_DOMAIN_CHECK_UNAVAILABLE'){
   showAuthMessage('Não foi possível validar o domínio agora. Nenhum e-mail foi enviado. Tente novamente.','error');
  }else if(/invalid login credentials|invalid email or password|invalid credentials/i.test(message)){
   showAuthMessage('E-mail ou senha inválido.','error');
  }else if(/email rate limit exceeded|rate limit.*email|email.*rate limit/i.test(message)){
   showAuthMessage('O serviço de e-mail atingiu o limite temporário de envios. Aguarde um pouco antes de tentar novamente. Não clique várias vezes em “Enviar confirmação”. Se o aviso continuar, a igreja precisará configurar um serviço SMTP próprio no Supabase.','error');
  }else if(/email not confirmed/i.test(message)){
   showAuthMessage('Confirme seu e-mail antes de entrar.','error');
  }else showAuthMessage(translateAuthError(err),'error');
 }finally{
  $('authSubmit').disabled=false;
  $('authSubmit').textContent=authMode==='member'?'Entrar no plano':authMode==='member_signup'?'Criar minha conta':authMode==='member_login'||authMode==='admin'?'Entrar':authMode==='member_link'?'Enviar confirmação':authMode==='member_finish'||authMode==='admin_finish'?'Salvar senha':'Criar acesso ADM';
  busy=false;
 }
}
"""
h, n = re.subn(r'async function authSubmit\(e\)\s*\{.*?(?=async function requestPasswordReset\()', lambda _: final_auth, h, count=1, flags=re.S)
if n != 1: raise SystemExit("Não consegui instalar o fluxo de vinculação e login por e-mail.")

final_reset = r"""async function requestPasswordReset(){
 const email=$('authEmail').value.trim().toLowerCase();
 if(!email){showAuthMessage('Digite o e-mail vinculado à sua conta.','error');return;}
 const recoveryRedirect=window.location.origin+window.location.pathname;
 const {error}=await supabase.auth.resetPasswordForEmail(email,{redirectTo:recoveryRedirect});
 if(error)showAuthMessage(translateAuthError(error),'error');
 else showAuthMessage('Se houver uma conta vinculada a este e-mail, enviaremos um link para criar uma nova senha. O acesso só será liberado depois que você salvar a nova senha.','success');
}
"""
h, n = re.subn(r'async function requestPasswordReset\(\)\s*\{.*?(?=function showAdminMessage)', lambda _: final_reset, h, count=1, flags=re.S)
if n != 1: raise SystemExit("Não consegui atualizar a recuperação de senha.")

# Connect the new email login, profile linking button, and password recovery flow.
h = h.replace(
 "const authSwitch=$('authSwitch');if(authSwitch)authSwitch.addEventListener('click',()=>setAuthMode(authMode==='member'?'admin':authMode==='admin_signup'?'admin':'member'));",
 "const memberLoginButton=$('authMemberLogin');if(memberLoginButton)memberLoginButton.addEventListener('click',()=>setAuthMode('member_login'));"
)
h = h.replace(
 "const connectAdmin=$('adminConnectBtn');if(connectAdmin)connectAdmin.addEventListener('click',()=>{setAuthMode('admin_link');showAuthGate();});",
 "const connectAdmin=$('adminConnectBtn');if(connectAdmin)connectAdmin.addEventListener('click',()=>{setAuthMode('member_link');showAuthGate();});"
)
h = h.replace(
 "setAuthMode('admin_finish');showAuthGate('Defina uma nova senha para concluir a recuperação do acesso administrativo.','success');",
 "setAuthMode(session?.user?.user_metadata?.coram_password_pending===true?'admin_finish':'member_finish');showAuthGate('Defina uma nova senha para recuperar o acesso à sua conta.','success');"
)
h = h.replace(
 "if(data?.session?.user)await loadAccount(data.session.user);else{setAuthMode('member_signup');showAuthGate();}",
 "if(data?.session?.user)await loadAccount(data.session.user);else{setAuthMode('member_signup');showAuthGate();}"
)
# After email confirmation, refresh the JWT so Supabase stops treating the account as anonymous.
h = h.replace(
 "if(event==='PASSWORD_RECOVERY'){",
 "if((event==='SIGNED_IN'||event==='USER_UPDATED')&&session?.user?.user_metadata?.coram_member_password_pending===true&&session?.user?.email_confirmed_at){\n    window.setTimeout(async()=>{try{const refreshed=await supabase.auth.refreshSession();if(refreshed?.data?.session?.user)await loadAccount(refreshed.data.session.user);}catch(error){console.warn('Não foi possível atualizar a sessão após a confirmação do e-mail:',error);}},0);\n   }\n   if(event==='PASSWORD_RECOVERY'||window.coramPasswordRecoveryPending){"
)
# Explain that email linking is optional and protects the existing anonymous profile.
h = h.replace(
 "Para participantes que entram só com nome, o perfil fica salvo neste navegador. Se trocar de aparelho ou apagar os dados, o acesso não poderá ser recuperado só pelo nome. O acesso ADM usa e-mail e senha.",
 "Entre com seu nome para começar. Vincule um e-mail no perfil para proteger suas leituras e recuperar a conta em outro aparelho."
)


# A gentle, one-time prompt after a participant creates their name-only account.
# It is non-modal, dismissible, and links directly to the existing email-linking flow.
h = h.replace(
 'async function loadAccount(user){',
 'async function loadAccount(user,showProtectionPrompt=false){',
 1
)
h = h.replace(
 'if(data.user)await loadAccount(data.user);',
 'if(data.user)await loadAccount(data.user,true);',
 1
)
prompt_script = r"""
function showAccountProtectionPrompt(){
 if(document.getElementById('coramAccountProtectionPrompt'))return;
 const name=(currentProfile?.full_name||'');
 const card=document.createElement('aside');
 card.id='coramAccountProtectionPrompt';
 card.setAttribute('role','status');
 card.setAttribute('aria-live','polite');
 card.innerHTML='<div class="coram-protect-icon" aria-hidden="true">🔒</div><div class="coram-protect-copy"><strong>Proteja seu progresso!</strong><span>Vincule seu e-mail para não perder suas leituras, mesmo se trocar de aparelho ou perder o acesso ao navegador.</span><div class="coram-protect-actions"><button type="button" class="coram-protect-link">Proteger meu progresso</button><button type="button" class="coram-protect-later" aria-label="Fechar aviso">Agora não</button></div></div>';
 const style=document.createElement('style');
 style.textContent='#coramAccountProtectionPrompt{position:fixed;z-index:10040;left:50%;bottom:calc(22px + env(safe-area-inset-bottom));transform:translateX(-50%);width:min(460px,calc(100vw - 28px));box-sizing:border-box;display:flex;gap:12px;align-items:flex-start;padding:15px 16px;border:1px solid #eadcc9;border-radius:16px;background:#fffdf9;color:#512630;box-shadow:0 12px 34px rgba(55,30,24,.16);font:500 12px/1.45 system-ui,sans-serif;animation:coramProtectIn .24s ease-out}#coramAccountProtectionPrompt .coram-protect-icon{font-size:23px;line-height:1.2}#coramAccountProtectionPrompt .coram-protect-copy{min-width:0;flex:1}#coramAccountProtectionPrompt strong{display:block;font-size:14px;margin-bottom:3px;color:#682632}#coramAccountProtectionPrompt span{display:block;color:#756965}#coramAccountProtectionPrompt .coram-protect-actions{display:flex;align-items:center;gap:12px;margin-top:10px;flex-wrap:wrap}#coramAccountProtectionPrompt button{font:700 11px system-ui,sans-serif;cursor:pointer;border:0}#coramAccountProtectionPrompt .coram-protect-link{background:#782532;color:white;border-radius:9px;padding:9px 12px}#coramAccountProtectionPrompt .coram-protect-later{background:transparent;color:#756965;padding:8px 2px}@keyframes coramProtectIn{from{opacity:0;translate:0 8px}to{opacity:1;translate:0 0}}@media(prefers-reduced-motion:reduce){#coramAccountProtectionPrompt{animation:none}}';
 document.head.appendChild(style);
 document.body.appendChild(card);
 const close=()=>{card.remove();style.remove();};
 card.querySelector('.coram-protect-later').addEventListener('click',close);
 card.querySelector('.coram-protect-link').addEventListener('click',()=>{
  close();
  if(typeof setAuthMode==='function'&&typeof showAuthGate==='function'){
   setAuthMode('member_link');
   showAuthGate();
  }
 });
 window.setTimeout(()=>{if(card.isConnected)close();},14000);
}
"""
if "function showAccountProtectionPrompt()" not in h:
 anchor = "async function loadAccount(user,showProtectionPrompt=false){"
 if anchor not in h: raise SystemExit("Não encontrei a função final de carregamento de conta.")
 h = h.replace(anchor, prompt_script + "\n" + anchor, 1)
load_needle = "hideAuthGate();renderHome();renderMonth();renderStats();await renderCommunity();"
if h.count(load_needle) != 1: raise SystemExit("Não encontrei o ponto único de carregamento final da interface.")
h = h.replace(load_needle, load_needle + "\n  if(showProtectionPrompt&&user?.is_anonymous===true)showAccountProtectionPrompt();", 1)
if "showAccountProtectionPrompt();" not in h or "loadAccount(data.user,true)" not in h:
 raise SystemExit("Validação do lembrete de proteção falhou.")

auth_error_helper = r"""function translateAuthError(error){
 const raw=String(error?.message||error||'').trim();
 const code=String(error?.code||'').toLowerCase();
 const rules=[
  [/invalid login credentials|invalid credentials/i,'E-mail ou senha incorretos. Confira os dados e tente novamente.'],
  [/email not confirmed/i,'Seu e-mail ainda não foi confirmado. Abra a mensagem enviada e confirme o endereço.'],
  [/user already registered|email.*already.*registered|already exists/i,'Já existe uma conta cadastrada com esse e-mail.'],
  [/password should be at least|weak password|password.*too short/i,'A senha precisa ter pelo menos 8 caracteres e ser mais difícil de adivinhar.'],
  [/same password/i,'Escolha uma senha diferente da senha atual.'],
  [/rate limit|too many requests/i,'Muitas tentativas em pouco tempo. Aguarde alguns minutos e tente novamente.'],
  [/network|fetch failed|failed to fetch/i,'Não foi possível conectar ao serviço. Verifique sua internet e tente novamente.'],
  [/expired|otp.*expired|token.*expired/i,'Este link expirou ou já foi utilizado. Solicite um novo e-mail.'],
  [/invalid.*otp|otp.*invalid|token.*invalid/i,'Este link não é válido ou já foi utilizado. Solicite um novo e-mail.']
 ];
 for(const [pattern,message] of rules)if(pattern.test(raw))return message;
 if(code==='over_email_send_rate_limit')return 'Muitos e-mails foram solicitados em pouco tempo. Aguarde e tente novamente.';
 if(code==='weak_password')return 'A senha escolhida é muito fácil. Escolha outra com pelo menos 8 caracteres.';
 return 'Não foi possível concluir a solicitação. Confira os dados e tente novamente.';
}"""
if "function translateAuthError(error)" not in h:
 h = h.replace("function normalizeMemberName(value){", auth_error_helper + "\nfunction normalizeMemberName(value){", 1)

# Build-time checks: the final app must expose both conversion and recovery paths.
for token in ["member_login","member_link","member_finish","updateUser({email,data:metadata}","signInWithPassword({email,password})","resetPasswordForEmail(email","recoveryHash.get('type')==='recovery'","window.coramPasswordRecoveryPending","O acesso só será liberado depois que você salvar a nova senha","function translateAuthError(error)"]:
 if token not in h: raise SystemExit("Validação de recuperação de conta falhou: "+token)



# Prevent the anonymous sign-in gate from flashing while the persisted session is restored.
h = h.replace(
    ".admin-note{padding:14px 16px;margin:16px 0 20px;border-radius:12px;background:#f8f3ed;color:#766865;font-size:11px;line-height:1.5}",
    ".admin-note{padding:14px 16px;margin:16px 0 20px;border-radius:12px;background:#f8f3ed;color:#766865;font-size:11px;line-height:1.5}\\nhtml:not(.coram-auth-ready) #authGate{visibility:hidden!important;opacity:0!important;pointer-events:none!important}"
)
h = h.replace(
    "const {data,error}=await supabase.auth.getSession();if(error)throw error;",
    "const {data,error}=await supabase.auth.getSession();if(error)throw error;"
)
h = h.replace(
    "hideAuthGate();renderHome();renderMonth();renderStats();await renderCommunity();",
    "hideAuthGate();renderHome();renderMonth();renderStats();await renderCommunity();"
)
h = h.replace(
    "console.error('Falha ao iniciar Plano Bíblico Coram Deo:',error);",
    "document.documentElement.classList.add('coram-auth-ready');console.error('Falha ao iniciar Plano Bíblico Coram Deo:',error);"
)
if "coram-auth-ready" not in h:
    raise SystemExit("Falha ao instalar proteção contra flash da tela de cadastro.")

# Regression guard: keep the auth gate hidden until loadAccount finishes.
startup = h.index("async function startApp(){")
session_lookup = h.index("const {data,error}=await supabase.auth.getSession()", startup)
account_lookup = h.index("if(data?.session?.user)await loadAccount(data.session.user)", session_lookup)
ready_lookup = h.index("document.documentElement.classList.add('coram-auth-ready')", account_lookup)
if not (startup < session_lookup < account_lookup < ready_lookup):
    raise SystemExit("A tela de autenticação pode aparecer antes da conta estar pronta.")

p.write_text(h, encoding="utf-8")
print("Acesso por nome único + administrador preparado.")
