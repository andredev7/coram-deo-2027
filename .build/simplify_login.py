from pathlib import Path
import sys,re
p=Path(sys.argv[1]); h=p.read_text(encoding="utf-8")
old="""<div class="auth-gate" id="authGate" role="dialog" aria-modal="true" aria-labelledby="authTitle">
  <div class="auth-panel">
    <div class="auth-brand"><img src="assets/coram-deo-logo.png" alt=""><span>CORAM DEO CHURCH<br>PLANO DE LEITURA · 2027</span></div>
    <h2 id="authTitle">Entre nessa jornada.</h2>
    <p id="authSubtitle">Acesse sua conta para acompanhar as leituras, conquistar medalhas e caminhar com a comunidade.</p>
    <form id="authForm">
      <div id="authNameWrap"><label for="authName">Seu nome</label><input id="authName" type="text" autocomplete="name" maxlength="70" placeholder="Como deseja aparecer na comunidade"></div>
      <label for="authEmail">E-mail</label><input id="authEmail" type="email" autocomplete="email" required placeholder="voce@email.com">
      <label for="authPassword">Senha</label><input id="authPassword" type="password" autocomplete="current-password" minlength="8" required placeholder="Pelo menos 8 caracteres">
      <button class="auth-action" id="authSubmit" type="submit">Entrar</button>
    </form>
    <button class="auth-switch" id="authSwitch" type="button">Ainda não tenho uma conta · Criar cadastro</button>
    <div class="auth-message" id="authMessage" role="status"></div>
    <div class="install-note">Depois de entrar, você pode instalar o app gratuitamente na tela inicial do celular. Seu e-mail não aparece para os outros membros.</div>
  </div>
</div>"""
new="""<div class="auth-gate" id="authGate" role="dialog" aria-modal="true" aria-labelledby="authTitle">
  <div class="auth-panel">
    <div class="auth-brand"><img src="assets/coram-deo-logo.png" alt=""><span>CORAM DEO CHURCH<br>PLANO DE LEITURA · 2027</span></div>
    <h2 id="authTitle">Vamos caminhar juntos?</h2>
    <p id="authSubtitle">Digite seu nome para entrar no plano bíblico e aparecer na comunidade.</p>
    <form id="authForm">
      <label for="authName">Seu nome</label>
      <input id="authName" type="text" autocomplete="name" maxlength="70" required placeholder="Como podemos chamar você?">
      <button class="auth-action" id="authSubmit" type="submit">Entrar</button>
    </form>
    <div class="auth-message" id="authMessage" role="status"></div>
    <div class="install-note">Seu perfil e seu progresso ficam salvos neste navegador. Para continuar com o mesmo perfil, use sempre este aparelho e navegador.</div>
  </div>
</div>"""
if old not in h: raise SystemExit("Formulário antigo não encontrado")
h=h.replace(old,new,1)
h=re.sub(r"^\s*\$\('accountEmail'\)\.textContent=.*?;\s*$"," $('accountEmail').textContent=currentUser?'Seu perfil está conectado neste aparelho.':'';",h,flags=re.M)
h=h.replace('<button id="logoutBtn" type="button">Sair da minha conta</button>','<button id="logoutBtn" type="button">Trocar de perfil neste aparelho</button>')
h=h.replace('Seu progresso fica salvo na sua conta e sincronizado entre os aparelhos em que você entrar.','Seu progresso fica salvo neste aparelho. Para manter o mesmo perfil, use sempre este navegador.')
a=h.index("function setAuthMode(mode)"); b=h.index("function showAuthGate",a)
h=h[:a]+"function setAuthMode(){hideAuthMessage();$('authTitle').textContent='Vamos caminhar juntos?';$('authSubtitle').textContent='Digite seu nome para entrar no plano bíblico e aparecer na comunidade.';$('authSubmit').textContent='Entrar';}\n"+h[b:]
a=h.index("async function authSubmit(e)"); b=h.index("async function startApp()",a)
h=h[:a]+"""async function authSubmit(e){
 e.preventDefault();if(busy||!supabase)return;
 const full_name=$('authName').value.trim();
 if(full_name.length<2){showAuthMessage('Digite seu nome (pelo menos 2 caracteres).','error');return;}
 busy=true;$('authSubmit').disabled=true;$('authSubmit').textContent='Entrando…';hideAuthMessage();
 try{
  const {data,error}=await supabase.auth.signInAnonymously({options:{data:{full_name}}});
  if(error)throw error;
  if(data.user)await loadAccount(data.user);
 }catch(err){
  const message=(err?.message||'Não foi possível entrar. Tente novamente.');
  if(/anonymous|disabled|not enabled/i.test(message)){
   showAuthMessage('O acesso pelo nome precisa ser ativado no Supabase: Authentication → Sign In / Providers → Anonymous Sign-Ins. Ative essa opção e tente novamente.','error');
  }else showAuthMessage(message,'error');
 }finally{$('authSubmit').disabled=false;$('authSubmit').textContent='Entrar';busy=false;}
}
"""+h[b:]
h=h.replace(" $('authSwitch').onclick=()=>setAuthMode(authMode==='login'?'signup':'login');$('authForm').addEventListener('submit',authSubmit);"," $('authForm').addEventListener('submit',authSubmit);")
h=h.replace(" $('logoutBtn').onclick=async()=>{const {error}=await supabase.auth.signOut();if(error)alert('Não foi possível sair. Tente novamente.');};"," $('logoutBtn').onclick=async()=>{if(confirm('Deseja sair deste perfil neste aparelho? Seu progresso continuará salvo no perfil.')){const {error}=await supabase.auth.signOut();if(error)alert('Não foi possível trocar de perfil. Tente novamente.');else $('authName').value='';}};")
h=h.replace("if(session?.user)await loadAccount(session.user);else{setAuthMode('login');showAuthGate();}","if(session?.user)await loadAccount(session.user);else{setAuthMode();showAuthGate();}")
h=h.replace("showAuthGate();setAuthMode('login');","showAuthGate();setAuthMode();")
h=h.replace("const desired=(user.user_metadata?.full_name||user.email?.split('@')[0]||'Membro').trim();","const desired=(user.user_metadata?.full_name||'Membro da comunidade').trim();")
h=h.replace("$('name').value=currentProfile.full_name||'';","$('name').value=currentProfile.full_name||user.user_metadata?.full_name||'';")
if any(x in h for x in ['id="authEmail"','id="authPassword"','id="authSwitch"']): raise SystemExit("Ainda há campos de email/senha")
if 'signInAnonymously' not in h: raise SystemExit("Sign in anon não inserido")
p.write_text(h,encoding="utf-8")
print("OK")
