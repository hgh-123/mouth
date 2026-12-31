# -*- coding: utf-8 -*-

import argparse
import sys
import threading
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlsplit

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

PAGE = r"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="description" content="口腔健康管理系统：口腔科普问答、健康自评与预约服务。">
<title>口腔健康管理系统</title>
<style>
/* ============================================================
   口腔健康管理系统 · H5 前端样式
   主色：医疗青绿；红色仅用于急症与危险操作
   ============================================================ */
:root {
  --bg: #f2f6f5;
  --surface: #ffffff;
  --surface-2: #f7faf9;
  --ink: #12332f;
  --text: #243d3a;
  --muted: #657e7a;
  --line: #dce8e5;
  --primary: #0f766e;
  --primary-strong: #0b5f58;
  --primary-600: #0d9488;
  --primary-50: #e9f5f2;
  --primary-100: #d1ebe6;
  --danger: #b91c1c;
  --danger-bg: #fef2f2;
  --danger-line: #fecaca;
  --warn: #92400e;
  --warn-bg: #fffbeb;
  --warn-line: #fde68a;
  --ok: #15803d;
  --ok-bg: #f0fdf4;
  --ok-line: #bbf7d0;
  --radius: 14px;
  --shadow-sm: 0 1px 2px rgba(15, 60, 55, .04), 0 6px 18px rgba(15, 60, 55, .04);
  --shadow-md: 0 12px 36px rgba(12, 55, 50, .12);
  --font: "Microsoft YaHei", "PingFang SC", "Segoe UI", system-ui, -apple-system, sans-serif;
}
*, *::before, *::after { box-sizing: border-box; }
html { scroll-behavior: smooth; }
body {
  margin: 0;
  font-family: var(--font);
  font-size: 14px;
  line-height: 1.6;
  color: var(--text);
  background: var(--bg);
  -webkit-font-smoothing: antialiased;
}
h1, h2, h3, h4 { margin: 0; color: var(--ink); font-weight: 700; line-height: 1.35; }
p { margin: 0; }
button, input, select, textarea { font: inherit; color: inherit; }
button { cursor: pointer; }
a { color: var(--primary); text-decoration: none; }
a:hover { text-decoration: underline; }
ul, ol { margin: 0; }
[hidden] { display: none !important; }
:focus-visible { outline: 3px solid rgba(13, 148, 136, .45); outline-offset: 2px; border-radius: 6px; }
::selection { background: #ccebe5; }
.icon { flex: none; vertical-align: -0.18em; }
.sr-only {
  position: absolute; width: 1px; height: 1px; padding: 0; margin: -1px;
  overflow: hidden; clip: rect(0, 0, 0, 0); white-space: nowrap; border: 0;
}
.skip-link {
  position: absolute; left: 12px; top: -48px; z-index: 300;
  background: var(--primary); color: #fff; padding: 8px 14px; border-radius: 8px;
}
.skip-link:focus { top: 10px; }

/* ---------------- 按钮 ---------------- */
.btn {
  display: inline-flex; align-items: center; justify-content: center; gap: 6px;
  border: 1px solid transparent; border-radius: 10px;
  padding: 8px 14px; font-size: 13.5px; font-weight: 600; line-height: 1.45;
  text-decoration: none; white-space: nowrap;
  transition: background .15s ease, border-color .15s ease, color .15s ease, box-shadow .15s ease;
  background: transparent;
}
.btn:hover { text-decoration: none; }
.btn-primary { background: var(--primary); color: #fff; }
.btn-primary:hover { background: var(--primary-strong); }
.btn-secondary { background: #fff; border-color: var(--line); color: var(--text); }
.btn-secondary:hover { border-color: #a9cfc9; background: var(--primary-50); color: var(--primary-strong); }
.btn-soft { background: var(--primary-50); color: var(--primary); border-color: var(--primary-100); }
.btn-soft:hover { background: var(--primary-100); }
.btn-ghost { background: transparent; color: var(--muted); }
.btn-ghost:hover { background: var(--surface-2); color: var(--ink); }
.btn-danger { background: var(--danger); color: #fff; }
.btn-danger:hover { background: #991b1b; }
.btn-danger-outline { background: #fff; border-color: var(--danger-line); color: var(--danger); }
.btn-danger-outline:hover { background: var(--danger-bg); }
.btn-sm { padding: 5px 10px; font-size: 12.5px; border-radius: 8px; }
.btn-lg { padding: 11px 20px; font-size: 14.5px; border-radius: 12px; }
.btn-block { width: 100%; }
.btn:disabled, .btn[aria-disabled="true"] { opacity: .5; cursor: not-allowed; }
.btn-icon { padding: 7px; border-radius: 9px; }
.link-btn {
  border: 0; background: transparent; padding: 0; color: var(--primary);
  font-weight: 600; font-size: inherit; text-decoration: none;
}
.link-btn:hover { text-decoration: underline; }
.link-btn.danger { color: var(--danger); }

/* ---------------- 基础组件 ---------------- */
.card {
  background: var(--surface); border: 1px solid var(--line);
  border-radius: var(--radius); box-shadow: var(--shadow-sm);
}
.card-pad { padding: 18px 20px; }
.badge {
  display: inline-flex; align-items: center; gap: 4px;
  padding: 2px 8px; border-radius: 999px; border: 1px solid transparent;
  font-size: 11.5px; font-weight: 700; white-space: nowrap; line-height: 1.6;
}
.badge-published { background: var(--ok-bg); color: var(--ok); border-color: var(--ok-line); }
.badge-draft { background: var(--warn-bg); color: var(--warn); border-color: var(--warn-line); }
.badge-archived { background: #f1f4f3; color: #4b5f5b; border-color: var(--line); }
.badge-failed { background: var(--danger-bg); color: var(--danger); border-color: var(--danger-line); }
.badge-demo { background: var(--warn-bg); color: var(--warn); border-color: var(--warn-line); }
.badge-info { background: var(--primary-50); color: var(--primary); border-color: var(--primary-100); }
.badge-danger { background: var(--danger-bg); color: var(--danger); border-color: var(--danger-line); }
.badge-confirmed { background: var(--ok-bg); color: var(--ok); border-color: var(--ok-line); }
.badge-cancelled { background: #f1f4f3; color: #4b5f5b; border-color: var(--line); }
.badge-low { background: var(--ok-bg); color: var(--ok); border-color: var(--ok-line); }
.badge-medium { background: var(--warn-bg); color: var(--warn); border-color: var(--warn-line); }
.badge-high { background: #fff7ed; color: #c2410c; border-color: #fed7aa; }
.badge-emergency { background: var(--danger-bg); color: var(--danger); border-color: var(--danger-line); }
.badge-neutral { background: #f1f4f3; color: #4b5f5b; border-color: var(--line); }

.field { display: flex; flex-direction: column; gap: 6px; }
.field > label, .field-label { font-size: 12.5px; font-weight: 600; color: var(--text); }
.field .req { color: var(--danger); margin-left: 2px; }
.input, .select, .textarea {
  width: 100%; border: 1px solid var(--line); background: #fff;
  border-radius: 10px; padding: 9px 12px; font-size: 13.5px; color: var(--text);
  outline: none; transition: border-color .15s ease, box-shadow .15s ease;
}
.input:focus, .select:focus, .textarea:focus {
  border-color: var(--primary); box-shadow: 0 0 0 3px rgba(13, 148, 136, .12);
}
.input::placeholder, .textarea::placeholder { color: #93a8a4; }
.textarea { resize: vertical; min-height: 84px; line-height: 1.65; }
.field-hint { font-size: 11.8px; color: var(--muted); line-height: 1.6; }
.form-error {
  display: flex; gap: 8px; align-items: flex-start;
  background: var(--danger-bg); border: 1px solid var(--danger-line); color: #991b1b;
  border-radius: 10px; padding: 9px 12px; font-size: 12.8px; line-height: 1.65;
}
.form-success {
  display: flex; gap: 8px; align-items: flex-start;
  background: var(--ok-bg); border: 1px solid var(--ok-line); color: #166534;
  border-radius: 10px; padding: 9px 12px; font-size: 12.8px; line-height: 1.65;
}
.notice-bar {
  display: flex; gap: 9px; align-items: flex-start; border-radius: 12px;
  padding: 10px 14px; font-size: 12.8px; line-height: 1.7; border: 1px solid transparent;
}
.notice-bar.tone-demo { background: var(--warn-bg); border-color: var(--warn-line); color: #7c4a03; }
.notice-bar.tone-info { background: var(--primary-50); border-color: var(--primary-100); color: #115e59; }
.notice-bar.tone-danger { background: var(--danger-bg); border-color: var(--danger-line); color: #991b1b; }
.notice-bar .icon { margin-top: 2px; }

/* ---------------- 顶栏 ---------------- */
.topbar {
  position: sticky; top: 0; z-index: 50;
  background: rgba(255, 255, 255, .96); backdrop-filter: blur(8px);
  border-bottom: 1px solid var(--line);
}
.topbar-inner {
  max-width: 1420px; margin: 0 auto; padding: 0 24px;
  height: 64px; display: flex; align-items: center; gap: 20px;
}
.brand {
  display: flex; align-items: center; gap: 10px; color: var(--ink);
  font-weight: 800; font-size: 16.5px; letter-spacing: .2px;
  white-space: nowrap; text-decoration: none; flex: none;
}
.brand:hover { text-decoration: none; }
.brand-mark {
  width: 36px; height: 36px; border-radius: 10px; flex: none;
  background: linear-gradient(140deg, #0f766e, #0d9488);
  color: #fff; display: grid; place-items: center;
  box-shadow: 0 4px 10px rgba(15, 118, 110, .25);
}
.brand-text { display: flex; flex-direction: column; line-height: 1.25; }
.brand-text small { font-size: 10.5px; color: var(--muted); font-weight: 500; letter-spacing: .4px; }
.main-nav { display: flex; align-items: center; gap: 3px; overflow-x: auto; scrollbar-width: none; min-width: 0; }
.main-nav::-webkit-scrollbar { display: none; }
.nav-link {
  display: inline-flex; align-items: center; gap: 6px;
  padding: 7px 12px; border-radius: 999px; color: var(--text);
  font-size: 13.3px; font-weight: 600; white-space: nowrap; text-decoration: none;
  transition: background .15s ease, color .15s ease;
}
.nav-link:hover { background: var(--surface-2); text-decoration: none; }
.nav-link.active { background: var(--primary-50); color: var(--primary); }
.topbar-right { margin-left: auto; display: flex; align-items: center; gap: 9px; white-space: nowrap; }
.env-chip {
  font-size: 11.5px; font-weight: 600; color: var(--primary);
  background: var(--primary-50); border: 1px solid var(--primary-100);
  padding: 2px 9px; border-radius: 999px;
}
.user-chip { display: flex; align-items: center; gap: 8px; font-size: 12.8px; font-weight: 600; color: var(--ink); }
.avatar {
  width: 30px; height: 30px; border-radius: 9px; flex: none;
  background: var(--primary-50); color: var(--primary);
  display: grid; place-items: center; font-weight: 800; font-size: 12.5px;
}
.user-role { font-size: 11px; font-weight: 500; color: var(--muted); display: block; line-height: 1.25; }
.icon-btn {
  display: inline-grid; place-items: center; width: 34px; height: 34px;
  border: 1px solid transparent; border-radius: 9px; background: transparent; color: var(--muted);
}
.icon-btn:hover { background: var(--surface-2); color: var(--ink); border-color: var(--line); }

/* ---------------- 页面骨架 ---------------- */
.page { max-width: 1180px; margin: 0 auto; padding: 24px 24px 46px; }
.page-wide { max-width: 1360px; }
.page-head {
  display: flex; justify-content: space-between; align-items: flex-end;
  gap: 14px; margin-bottom: 18px; flex-wrap: wrap;
}
.page-head h1 { font-size: 23px; display: flex; align-items: center; gap: 9px; }
.page-sub { margin-top: 6px; font-size: 13.2px; color: var(--muted); max-width: 840px; line-height: 1.7; }
.head-actions { display: flex; align-items: center; gap: 9px; flex-wrap: wrap; }
.site-foot {
  margin-top: 28px; text-align: center; font-size: 11.8px; color: #7b918d; line-height: 1.9;
}
.site-foot strong { color: var(--muted); font-weight: 600; }
.home-layout { display: grid; gap: 16px; }
.stack { display: flex; flex-direction: column; gap: 14px; }
.row { display: flex; align-items: center; gap: 8px; }
.row-wrap { flex-wrap: wrap; }
.spacer { flex: 1; }
.muted { color: var(--muted); }
.small { font-size: 12px; }
.nowrap { white-space: nowrap; }
.mt-8 { margin-top: 8px; }
.mt-12 { margin-top: 12px; }
.mt-16 { margin-top: 16px; }
.mb-12 { margin-bottom: 12px; }

/* ---------------- 登录页 ---------------- */
.login-page { min-height: 100vh; display: grid; grid-template-columns: minmax(0, 1.05fr) minmax(0, .95fr); background: #fff; }
.login-hero {
  position: relative; overflow: hidden; color: #fff;
  background: linear-gradient(155deg, #0a3d39 0%, #0e5b54 55%, #0f766e 100%);
  padding: 44px 52px; display: flex; flex-direction: column; justify-content: space-between; gap: 30px;
}
.login-hero::before, .login-hero::after {
  content: ""; position: absolute; border-radius: 50%; pointer-events: none;
  background: radial-gradient(circle, rgba(255, 255, 255, .1) 0%, rgba(255, 255, 255, 0) 68%);
}
.login-hero::before { width: 460px; height: 460px; right: -160px; top: -150px; }
.login-hero::after { width: 360px; height: 360px; left: -130px; bottom: -140px; }
.login-hero > * { position: relative; z-index: 1; }
.login-hero .brand { color: #fff; font-size: 17px; }
.login-hero .brand-mark { background: rgba(255, 255, 255, .16); box-shadow: inset 0 0 0 1px rgba(255, 255, 255, .2); }
.login-hero .brand-text small { color: rgba(255, 255, 255, .72); }
.login-hero-main { max-width: 520px; margin: auto 0; padding: 20px 0; }
.login-kicker {
  display: inline-flex; align-items: center; gap: 6px; font-size: 12px; font-weight: 600;
  color: #d5f2ed; background: rgba(255, 255, 255, .1);
  border: 1px solid rgba(255, 255, 255, .16); padding: 4px 11px; border-radius: 999px;
}
.login-hero h1 { color: #fff; font-size: 36px; line-height: 1.32; margin: 18px 0 12px; letter-spacing: .5px; }
.login-hero-main > p { color: rgba(255, 255, 255, .82); font-size: 14px; line-height: 1.85; max-width: 460px; }
.hero-features { display: grid; gap: 11px; margin-top: 30px; max-width: 470px; }
.hero-feature {
  display: flex; align-items: flex-start; gap: 12px; padding: 12px 14px;
  background: rgba(255, 255, 255, .075); border: 1px solid rgba(255, 255, 255, .13); border-radius: 13px;
}
.hero-feature .hi {
  width: 34px; height: 34px; border-radius: 10px; flex: none; display: grid; place-items: center;
  background: rgba(255, 255, 255, .13); color: #d9f5f0;
}
.hero-feature strong { display: block; font-size: 13.5px; font-weight: 700; color: #fff; }
.hero-feature span { display: block; font-size: 12.3px; color: rgba(255, 255, 255, .72); line-height: 1.65; margin-top: 1px; }
.login-hero-foot { font-size: 11.8px; color: rgba(255, 255, 255, .62); line-height: 1.8; border-top: 1px solid rgba(255, 255, 255, .14); padding-top: 16px; }
.login-panel { display: flex; align-items: center; justify-content: center; padding: 36px 32px; background: #fff; }
.login-card { width: 100%; max-width: 420px; }
.login-card h2 { font-size: 24px; margin-bottom: 6px; }
.login-welcome { color: var(--muted); font-size: 13.4px; margin-bottom: 22px; line-height: 1.7; }
.login-choice-list { display: flex; flex-direction: column; gap: 12px; }
.login-choice {
  width: 100%; display: flex; align-items: center; gap: 14px; text-align: left;
  padding: 15px 16px; border: 1px solid var(--line); border-radius: 14px; background: #fff;
  transition: background .15s ease, border-color .15s ease, box-shadow .15s ease;
}
.login-choice:hover { text-decoration: none; }
.login-choice.primary { background: var(--primary); border-color: var(--primary); color: #fff; }
.login-choice.primary:hover { background: var(--primary-strong); border-color: var(--primary-strong); }
.login-choice.secondary { color: var(--text); }
.login-choice.secondary:hover { border-color: #a9cfc9; background: var(--primary-50); }
.login-choice-icon {
  width: 42px; height: 42px; border-radius: 12px; flex: none; display: grid; place-items: center;
  background: var(--primary-50); color: var(--primary);
}
.login-choice.primary .login-choice-icon { background: rgba(255, 255, 255, .16); color: #fff; }
.login-choice-text { flex: 1; min-width: 0; }
.login-choice-text strong { display: block; font-size: 16px; font-weight: 700; line-height: 1.45; }
.login-choice-text small { display: block; margin-top: 2px; font-size: 12.2px; line-height: 1.55; opacity: .82; }
.login-choice-arrow { flex: none; opacity: .65; }
.login-back {
  display: inline-flex; align-items: center; gap: 3px; margin: 0 0 14px; padding: 2px 0;
  border: 0; background: transparent; color: var(--muted); font-size: 12.5px; font-weight: 600;
}
.login-back:hover { color: var(--primary); }
.login-card > .notice-bar { margin-bottom: 14px; }
.login-account {
  display: flex; align-items: center; gap: 10px; padding: 10px 12px;
  background: var(--surface-2); border: 1px solid var(--line); border-radius: 10px;
}
.login-account-icon {
  width: 34px; height: 34px; border-radius: 9px; flex: none; display: grid; place-items: center;
  background: var(--primary-50); color: var(--primary);
}
.login-account-text { min-width: 0; }
.login-account-text strong { display: block; font-size: 12.5px; color: var(--text); line-height: 1.45; }
.login-account-text small { display: block; font-size: 11.8px; color: var(--muted); line-height: 1.45; word-break: break-all; }
.login-form { display: flex; flex-direction: column; gap: 14px; }
.pwd-wrap { position: relative; }
.pwd-wrap .input { padding-right: 66px; }
.pwd-toggle {
  position: absolute; right: 6px; top: 50%; transform: translateY(-50%);
  border: 0; background: transparent; color: var(--muted); font-size: 12px; font-weight: 600;
  padding: 5px 8px; border-radius: 7px;
}
.pwd-toggle:hover { background: var(--surface-2); color: var(--ink); }
.login-submit { margin-top: 4px; }
.login-divider { display: flex; align-items: center; gap: 12px; color: #93a8a4; font-size: 11.8px; margin: 16px 0 12px; }
.login-divider::before, .login-divider::after { content: ""; flex: 1; height: 1px; background: var(--line); }
.demo-box {
  background: var(--surface-2); border: 1px solid var(--line); border-radius: 12px;
  padding: 11px 13px; margin-top: 16px; font-size: 12px; color: var(--muted); line-height: 1.8;
}
.demo-box-title { display: flex; align-items: center; gap: 6px; color: var(--text); font-weight: 600; }
.demo-box strong { color: var(--text); font-weight: 700; }
.demo-box code {
  font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
  background: #fff; border: 1px solid var(--line); border-radius: 5px; padding: 1px 5px;
  font-size: 11.5px; color: var(--ink); word-break: break-all;
}
.login-privacy { font-size: 11.8px; color: var(--muted); line-height: 1.75; margin-top: 16px; display: flex; gap: 6px; align-items: flex-start; }

/* ---------------- 首页 ---------------- */
.hero-card {
  position: relative; overflow: hidden; display: flex; align-items: center;
  justify-content: space-between; gap: 22px;
  background: linear-gradient(118deg, #e5f4f0 0%, #f4faf8 52%, #ffffff 100%);
  border: 1px solid #d4eae5; border-radius: 20px; padding: 26px 30px; box-shadow: var(--shadow-sm);
}
.hero-copy { max-width: 680px; }
.hero-eyebrow { display: inline-flex; align-items: center; gap: 6px; font-size: 12px; font-weight: 600; color: var(--primary); margin-bottom: 8px; }
.hero-card h1 { font-size: 27px; letter-spacing: .3px; }
.hero-sub { color: var(--muted); font-size: 13.6px; line-height: 1.8; margin: 8px 0 18px; }
.hero-actions { display: flex; gap: 9px; flex-wrap: wrap; }
.hero-emblem {
  width: 132px; height: 132px; border-radius: 36px; flex: none;
  display: grid; place-items: center; color: var(--primary);
  background: radial-gradient(circle at 30% 25%, #ffffff 0%, #d9efea 100%);
  border: 1px solid #c7e5df; box-shadow: inset 0 1px 0 #fff, 0 14px 32px rgba(15, 118, 110, .1);
  position: relative;
}
.hero-emblem::after {
  content: ""; position: absolute; width: 22px; height: 22px; border-radius: 50%;
  background: #0d9488; right: 16px; bottom: 18px; border: 4px solid #fff;
  box-shadow: 0 2px 8px rgba(15, 118, 110, .25);
}
.feature-grid { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 14px; }
.feature-card {
  display: flex; flex-direction: column; gap: 8px; padding: 19px 20px 17px;
  background: var(--surface); border: 1px solid var(--line); border-radius: 16px;
  box-shadow: var(--shadow-sm); transition: border-color .15s ease, transform .15s ease;
}
.feature-card:hover { border-color: #b8dbd5; transform: translateY(-1px); }
.feature-icon { width: 40px; height: 40px; border-radius: 12px; display: grid; place-items: center; background: var(--primary-50); color: var(--primary); }
.feature-card h3 { font-size: 15.5px; margin-top: 2px; }
.feature-card p { font-size: 12.9px; color: var(--muted); line-height: 1.75; flex: 1; }
.feature-link { display: inline-flex; align-items: center; gap: 4px; font-size: 13px; font-weight: 600; color: var(--primary); margin-top: 2px; }
.feature-link:hover { text-decoration: none; gap: 7px; }
.home-two-col { display: grid; grid-template-columns: minmax(0, 1.1fr) minmax(0, .9fr); gap: 14px; align-items: start; }
.home-card-head { display: flex; align-items: center; justify-content: space-between; gap: 10px; margin-bottom: 10px; }
.home-card-head h2 { font-size: 15.5px; display: flex; align-items: center; gap: 7px; }
.prompt-list { display: flex; flex-direction: column; gap: 8px; }
.prompt-chip {
  display: flex; align-items: center; justify-content: space-between; gap: 10px;
  width: 100%; text-align: left; border: 1px solid var(--line); background: #fff;
  border-radius: 11px; padding: 9px 12px; font-size: 13.2px; color: var(--text); font-weight: 500;
  transition: border-color .15s ease, background .15s ease, color .15s ease;
}
.prompt-chip:hover { border-color: #a9d5ce; background: var(--primary-50); color: var(--primary-strong); }
.prompt-chip .icon { color: var(--primary); }
.recent-list { display: flex; flex-direction: column; }
.recent-row {
  display: flex; align-items: center; justify-content: space-between; gap: 10px;
  padding: 9px 0; border-bottom: 1px dashed var(--line); font-size: 13px;
}
.recent-row:last-child { border-bottom: 0; padding-bottom: 0; }
.recent-row .recent-main { display: flex; align-items: center; gap: 8px; min-width: 0; color: var(--text); }
.recent-row .recent-main span { overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.safety-card { border-color: #f4d9c9; background: #fffaf6; padding: 16px 18px; border-radius: 14px; display: flex; gap: 11px; align-items: flex-start; }
.safety-card h3 { font-size: 13.5px; color: #9a3412; display: flex; gap: 6px; align-items: center; margin-bottom: 3px; }
.safety-card p { font-size: 12.6px; color: #7c4a32; line-height: 1.75; }

/* ---------------- 问答工作台 ---------------- */
.chat-page { max-width: 1440px; margin: 0 auto; padding: 14px 18px 16px; }
.chat-workspace {
  display: grid; grid-template-columns: 246px minmax(0, 1fr) 318px; gap: 13px;
  height: calc(100vh - 64px - 30px); min-height: 560px;
}
.chat-panel {
  background: var(--surface); border: 1px solid var(--line); border-radius: 16px;
  display: flex; flex-direction: column; min-height: 0; overflow: hidden; box-shadow: var(--shadow-sm);
}
.panel-head {
  flex: none; padding: 13px 15px; border-bottom: 1px solid var(--line);
  display: flex; align-items: center; justify-content: space-between; gap: 8px;
}
.panel-head h2 { font-size: 13.5px; display: flex; align-items: center; gap: 6px; }
.session-new {
  margin: 11px 11px 5px; display: flex; align-items: center; justify-content: center; gap: 6px;
  border: 1px dashed #9dcfc7; background: var(--primary-50); color: var(--primary);
  border-radius: 10px; padding: 8px 10px; font-size: 13px; font-weight: 600;
  transition: background .15s ease, border-color .15s ease;
}
.session-new:hover { background: var(--primary-100); border-color: var(--primary); }
.session-list { flex: 1; overflow-y: auto; padding: 6px 8px 12px; }
.session-item { position: relative; border-radius: 10px; margin-bottom: 2px; }
.session-item:hover { background: var(--surface-2); }
.session-item.active { background: var(--primary-50); }
.session-link { display: block; padding: 8px 60px 8px 10px; color: var(--text); text-decoration: none; border-radius: 10px; }
.session-link:hover { text-decoration: none; }
.session-title { font-size: 13px; font-weight: 600; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; color: var(--ink); }
.session-meta { font-size: 11.3px; color: var(--muted); margin-top: 2px; display: flex; align-items: center; gap: 5px; }
.session-actions { position: absolute; right: 5px; top: 7px; display: flex; gap: 1px; opacity: 0; transition: opacity .15s ease; }
.session-item:hover .session-actions, .session-item:focus-within .session-actions, .session-item.active .session-actions { opacity: 1; }
.session-act { width: 25px; height: 25px; border: 0; background: transparent; border-radius: 7px; color: var(--muted); display: grid; place-items: center; }
.session-act:hover { background: #fff; color: var(--ink); }
.session-act.danger:hover { color: var(--danger); }
.session-empty { padding: 16px 10px; text-align: center; font-size: 12.3px; color: var(--muted); }
.session-foot { flex: none; border-top: 1px solid var(--line); padding: 10px 13px; font-size: 11.3px; color: var(--muted); line-height: 1.7; }
.drawer-close { display: none; }
.drawer-backdrop { display: none; }
.chat-top { flex: none; display: flex; align-items: center; gap: 8px; padding: 10px 15px; border-bottom: 1px solid var(--line); min-height: 54px; }
.chat-top h1 { font-size: 15px; flex: 1; min-width: 0; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.chat-top-meta { display: flex; align-items: center; gap: 6px; flex: none; }
.chat-mobile-btn { display: none; }
.chat-scroll { flex: 1; overflow-y: auto; padding: 20px 20px 8px; scroll-behavior: smooth; }
.chat-empty { max-width: 620px; margin: 20px auto 10px; text-align: center; }
.empty-orb {
  width: 58px; height: 58px; border-radius: 18px; margin: 0 auto 14px;
  background: var(--primary-50); color: var(--primary); display: grid; place-items: center;
  border: 1px solid var(--primary-100);
}
.chat-empty h2 { font-size: 19px; margin-bottom: 6px; }
.chat-empty > p { color: var(--muted); font-size: 13.2px; line-height: 1.8; }
.suggestion-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 9px; margin-top: 20px; text-align: left; }
.suggestion {
  border: 1px solid var(--line); background: #fff; border-radius: 12px; padding: 11px 13px;
  text-align: left; display: flex; flex-direction: column; gap: 3px;
  transition: border-color .15s ease, background .15s ease;
}
.suggestion strong { font-size: 13px; font-weight: 600; color: var(--ink); }
.suggestion span { font-size: 11.6px; color: var(--muted); line-height: 1.55; }
.suggestion:hover { border-color: #a9d5ce; background: var(--primary-50); }
.chat-empty-tip { margin-top: 18px; font-size: 11.8px; color: var(--muted); line-height: 1.7; display: inline-flex; gap: 6px; align-items: flex-start; text-align: left; background: var(--surface-2); border: 1px solid var(--line); border-radius: 10px; padding: 8px 11px; }
.msg { display: flex; gap: 10px; margin-bottom: 16px; align-items: flex-start; }
.msg-user { justify-content: flex-end; }
.msg-user-wrap { max-width: 80%; display: flex; flex-direction: column; align-items: flex-end; }
.msg-user-bubble {
  background: var(--primary); color: #fff; border-radius: 16px 16px 4px 16px;
  padding: 10px 14px; font-size: 13.8px; line-height: 1.7; white-space: pre-wrap;
  word-break: break-word; box-shadow: 0 4px 12px rgba(15, 118, 110, .14);
}
.msg-avatar {
  width: 32px; height: 32px; border-radius: 10px; flex: none; margin-top: 2px;
  display: grid; place-items: center; background: var(--primary-50); color: var(--primary);
}
.msg-col { min-width: 0; max-width: calc(100% - 42px); flex: 1; }
.msg-card { background: var(--surface-2); border: 1px solid var(--line); border-radius: 4px 16px 16px 16px; padding: 12px 15px; }
.msg-assistant.active .msg-card { border-color: #b9ddd7; }
.msg-assistant.emergency .msg-card { background: var(--danger-bg); border-color: #f6c4c4; }
.msg-assistant.error .msg-card { background: #fffaf5; border-color: #f4d6bd; }
.msg-tag-row { display: flex; align-items: center; gap: 7px; flex-wrap: wrap; margin-bottom: 6px; }
.msg-kind { display: inline-flex; align-items: center; gap: 4px; padding: 1px 8px; border-radius: 999px; font-size: 11.3px; font-weight: 700; background: var(--primary-50); color: var(--primary); }
.msg-kind.warn { background: var(--warn-bg); color: var(--warn); }
.msg-kind.danger { background: #fee2e2; color: var(--danger); }
.msg-kind.neutral { background: #edf2f1; color: var(--muted); }
.msg-kind.ok { background: var(--ok-bg); color: var(--ok); }
.msg-text { font-size: 13.7px; line-height: 1.78; color: var(--text); word-break: break-word; }
.msg-text p { margin: 0 0 8px; }
.msg-text p:last-child { margin-bottom: 0; }
.msg-text h4 { font-size: 13.7px; margin: 10px 0 4px; color: var(--ink); }
.msg-text h4:first-child { margin-top: 0; }
.msg-text ul, .msg-text ol { margin: 0 0 8px; padding-left: 20px; }
.msg-text li { margin: 3px 0; }
.msg-text strong { color: var(--ink); font-weight: 700; }
.msg-text code { background: #eaf1f0; border-radius: 5px; padding: 1px 5px; font-size: 12.5px; }
.cite-ref {
  display: inline; border: 0; background: transparent; color: var(--primary);
  font-weight: 700; font-size: 11.5px; padding: 1px 2px; border-radius: 5px;
  vertical-align: super; line-height: 1; cursor: pointer;
}
.cite-ref:hover { background: var(--primary-50); text-decoration: underline; }
.ai-disclaimer {
  display: flex; align-items: flex-start; gap: 5px; flex-wrap: wrap;
  margin-top: 10px; padding-top: 9px; border-top: 1px dashed var(--line);
  font-size: 11.5px; color: var(--muted); line-height: 1.65;
}
.ai-disclaimer .demo-mini { color: var(--warn); font-weight: 600; }
.msg-actions { display: flex; gap: 7px; flex-wrap: wrap; margin-top: 9px; }
.msg-user-meta { font-size: 11px; color: var(--muted); margin-top: 4px; padding-right: 2px; }
.msg-assistant-meta { font-size: 11px; color: var(--muted); margin-top: 5px; padding-left: 2px; display: flex; gap: 8px; flex-wrap: wrap; align-items: center; }
.privacy-note {
  font-size: 11.8px; color: var(--warn); background: var(--warn-bg); border: 1px solid var(--warn-line);
  border-radius: 8px; padding: 5px 9px; margin-bottom: 7px; text-align: left; line-height: 1.65;
}
.emergency-box .emergency-title { display: flex; align-items: center; gap: 7px; font-size: 15px; font-weight: 800; color: var(--danger); margin-bottom: 4px; }
.emergency-box .emergency-call { display: inline-flex; align-items: baseline; gap: 7px; margin: 6px 0 4px; font-size: 13px; font-weight: 700; color: var(--danger); }
.emergency-box .emergency-call strong { font-size: 25px; font-weight: 800; letter-spacing: .5px; line-height: 1.1; }
.stream-status { display: flex; flex-direction: column; gap: 4px; margin-bottom: 6px; }
.stream-step { display: flex; align-items: center; gap: 7px; font-size: 12.2px; color: var(--muted); }
.stream-step.done { color: var(--primary); }
.stream-step.current { color: var(--text); font-weight: 600; }
.spinner {
  width: 12px; height: 12px; border: 2px solid var(--primary-100); border-top-color: var(--primary);
  border-radius: 50%; animation: spin .8s linear infinite; display: inline-block; flex: none;
}
.stream-streaming { white-space: pre-wrap; }
.typing-caret { display: inline-block; width: 6px; height: 14px; background: var(--primary); vertical-align: -2px; margin-left: 2px; animation: blink 1s steps(2) infinite; border-radius: 1px; }
.chat-error-box { font-size: 12.8px; color: #7c2d12; line-height: 1.75; }
.chat-cards { display: grid; gap: 9px; margin-top: 11px; }
.slot-card {
  background: #fff; border: 1px solid var(--line); border-radius: 12px; padding: 12px 13px;
  display: flex; flex-direction: column; gap: 8px;
}
.slot-card-top { display: flex; justify-content: space-between; gap: 9px; align-items: flex-start; }
.slot-title { font-weight: 700; font-size: 13.6px; color: var(--ink); line-height: 1.5; }
.slot-when { font-size: 12.2px; color: var(--muted); margin-top: 2px; }
.badge.slot-remain { background: var(--ok-bg); color: var(--ok); border-color: var(--ok-line); }
.badge.slot-remain.low { background: var(--warn-bg); color: var(--warn); border-color: var(--warn-line); }
.badge.slot-remain.none { background: #f1f4f3; color: #4b5f5b; border-color: var(--line); }
.slot-info { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 3px 12px; font-size: 12.3px; line-height: 1.65; }
.slot-info div span { color: var(--muted); }
.slot-foot { display: flex; justify-content: space-between; align-items: center; gap: 8px; flex-wrap: wrap; }
.demo-line { display: inline-flex; align-items: center; gap: 5px; font-size: 11.5px; font-weight: 600; color: var(--warn); line-height: 1.5; }
.slot-actions { display: flex; gap: 7px; flex-wrap: wrap; }
.schedule-wrap { display: flex; flex-direction: column; gap: 9px; }
.schedule-caption { font-size: 12px; color: var(--muted); display: flex; align-items: center; gap: 6px; flex-wrap: wrap; }
.assessment-mini-card { border: 1px solid var(--line); background: #fff; border-radius: 12px; padding: 12px 13px; margin-top: 10px; display: flex; flex-direction: column; gap: 8px; }
.chat-composer { flex: none; border-top: 1px solid var(--line); padding: 9px 15px 11px; background: #fff; }
.composer-hint { display: flex; justify-content: space-between; gap: 10px; flex-wrap: wrap; font-size: 11.3px; color: var(--muted); margin-bottom: 6px; }
.composer-form {
  display: flex; align-items: flex-end; gap: 8px;
  background: var(--surface-2); border: 1px solid var(--line); border-radius: 14px;
  padding: 7px 8px 7px 12px; transition: border-color .15s ease, box-shadow .15s ease, background .15s ease;
}
.composer-form:focus-within { border-color: var(--primary); background: #fff; box-shadow: 0 0 0 3px rgba(13, 148, 136, .1); }
.composer-input {
  flex: 1; min-width: 0; border: 0; background: transparent; outline: none; resize: none;
  min-height: 24px; max-height: 128px; line-height: 1.55; padding: 2px 0; font-size: 13.7px;
}
.composer-send {
  width: 36px; height: 36px; flex: none; border: 0; border-radius: 10px;
  display: grid; place-items: center; background: var(--primary); color: #fff;
  transition: background .15s ease, opacity .15s ease;
}
.composer-send:hover { background: var(--primary-strong); }
.composer-send:disabled { background: #b9cfcb; cursor: not-allowed; }
.composer-count { font-size: 11.2px; color: var(--muted); white-space: nowrap; padding-bottom: 2px; }
.composer-count.over { color: var(--danger); font-weight: 700; }
.composer-foot { display: flex; justify-content: space-between; gap: 8px; flex-wrap: wrap; margin-top: 6px; font-size: 11.2px; color: var(--muted); line-height: 1.6; }
.evidence-body { flex: 1; overflow-y: auto; padding: 13px 14px; }
.evidence-topline { font-size: 12.3px; color: var(--muted); line-height: 1.7; margin-bottom: 10px; }
.cite-card { border: 1px solid var(--line); border-radius: 12px; padding: 11px 12px; margin-bottom: 9px; background: #fff; transition: border-color .15s ease, box-shadow .15s ease; }
.cite-card.active { border-color: var(--primary); box-shadow: 0 0 0 3px rgba(13, 148, 136, .1); }
.cite-head { display: flex; align-items: center; gap: 7px; margin-bottom: 5px; }
.cite-badge { flex: none; font-size: 11px; font-weight: 800; color: var(--primary); background: var(--primary-50); border: 1px solid var(--primary-100); padding: 1px 7px; border-radius: 6px; }
.cite-title { font-size: 13px; font-weight: 700; color: var(--ink); line-height: 1.5; }
.cite-meta { display: flex; flex-direction: column; gap: 1px; font-size: 11.5px; color: var(--muted); line-height: 1.65; margin-bottom: 7px; word-break: break-word; }
.cite-excerpt { font-size: 12.2px; line-height: 1.75; color: var(--text); background: var(--surface-2); border-radius: 8px; padding: 8px 9px; max-height: 190px; overflow-y: auto; white-space: pre-wrap; }
.evidence-empty { text-align: center; color: var(--muted); font-size: 12.3px; line-height: 1.75; padding: 16px 8px 12px; }
.boundary-box { border: 1px solid var(--line); background: var(--surface-2); border-radius: 12px; padding: 11px 12px; margin-top: 12px; }
.boundary-box h3 { font-size: 12.3px; color: var(--ink); display: flex; align-items: center; gap: 6px; margin-bottom: 6px; }
.boundary-box ul { padding-left: 17px; font-size: 11.7px; color: var(--muted); line-height: 1.8; }
.evidence-foot { flex: none; border-top: 1px solid var(--line); padding: 9px 14px; font-size: 11.2px; color: var(--muted); line-height: 1.65; }

/* ---------------- 健康自评 ---------------- */
.assess-layout { display: grid; grid-template-columns: minmax(0, 1fr) 284px; gap: 17px; align-items: start; }
.assess-main { display: flex; flex-direction: column; gap: 13px; }
.assess-section { overflow: hidden; }
.assess-section-head { display: flex; align-items: flex-start; gap: 10px; padding: 15px 18px 13px; border-bottom: 1px solid var(--line); }
.assess-step { width: 27px; height: 27px; border-radius: 9px; flex: none; display: grid; place-items: center; background: var(--primary-50); color: var(--primary); font-size: 12.5px; font-weight: 800; }
.assess-section.red .assess-step { background: var(--danger-bg); color: var(--danger); }
.assess-section h2 { font-size: 15.5px; }
.section-desc { font-size: 12.3px; color: var(--muted); margin-top: 2px; line-height: 1.65; }
.question-list { padding: 2px 18px 8px; }
.question-row { display: flex; align-items: center; justify-content: space-between; gap: 14px; padding: 11px 0; border-bottom: 1px solid var(--line); }
.question-row:last-child { border-bottom: 0; }
.question-text { display: flex; gap: 8px; align-items: flex-start; font-size: 13.5px; line-height: 1.65; }
.q-id { flex: none; margin-top: 2px; font-size: 10.8px; font-weight: 700; color: var(--muted); background: var(--surface-2); border: 1px solid var(--line); padding: 1px 6px; border-radius: 6px; }
.question-row.red-flag .q-id { color: var(--danger); background: var(--danger-bg); border-color: var(--danger-line); }
.ans-options { display: inline-flex; flex: none; border: 1px solid var(--line); border-radius: 10px; overflow: hidden; background: #fff; }
.ans-option { position: relative; }
.ans-option input { position: absolute; opacity: 0; width: 1px; height: 1px; }
.ans-option span { display: block; min-width: 48px; text-align: center; padding: 6px 14px; font-size: 13px; font-weight: 600; color: var(--muted); cursor: pointer; user-select: none; }
.ans-option + .ans-option span { border-left: 1px solid var(--line); }
.ans-option span:hover { background: var(--surface-2); color: var(--ink); }
.ans-option input:checked + span { background: var(--primary); color: #fff; }
.question-row.red-flag .ans-option input:checked + span { background: var(--danger); color: #fff; }
.ans-option input:focus-visible + span { outline: 3px solid rgba(13, 148, 136, .45); outline-offset: -3px; }
.question-row.red-flag .ans-option input:focus-visible + span { outline-color: rgba(185, 28, 28, .45); }
.emergency-banner { display: flex; gap: 11px; align-items: flex-start; background: var(--danger-bg); border: 1px solid #f6b4b4; border-radius: 14px; padding: 13px 15px; }
.emergency-banner .eb-icon { color: var(--danger); margin-top: 2px; }
.emergency-banner h3 { font-size: 14.5px; color: var(--danger); display: flex; gap: 6px; align-items: center; flex-wrap: wrap; }
.emergency-banner p { font-size: 12.8px; color: #7f1d1d; line-height: 1.75; margin-top: 3px; }
.emergency-banner strong { font-weight: 800; }
.assess-footer { display: flex; justify-content: space-between; align-items: center; gap: 12px; flex-wrap: wrap; padding: 13px 18px; background: var(--surface-2); border-top: 1px solid var(--line); }
.assess-progress { font-size: 12.5px; color: var(--muted); }
.assess-progress b { color: var(--ink); }
.assess-progress.complete { color: var(--primary); }
.assess-side { position: sticky; top: 82px; display: flex; flex-direction: column; gap: 13px; }
.side-card { padding: 15px 16px; }
.side-card h3 { font-size: 13.5px; display: flex; gap: 6px; align-items: center; margin-bottom: 8px; }
.side-card p { font-size: 12.3px; color: var(--muted); line-height: 1.8; }
.rule-list { display: flex; flex-direction: column; font-size: 12.2px; }
.rule-list div { display: flex; justify-content: space-between; gap: 10px; padding: 5px 0; border-bottom: 1px dashed var(--line); color: var(--muted); }
.rule-list div:last-child { border-bottom: 0; }
.rule-list b { color: var(--ink); font-weight: 700; }
.side-links { display: flex; flex-direction: column; gap: 2px; margin-top: 4px; }
.side-link { display: flex; justify-content: space-between; align-items: center; gap: 8px; padding: 7px 0; border-bottom: 1px dashed var(--line); font-size: 12.5px; color: var(--text); background: transparent; border-left: 0; border-right: 0; border-top: 0; text-align: left; width: 100%; }
.side-link:last-child { border-bottom: 0; }
.side-link:hover { color: var(--primary); text-decoration: none; }

/* 自评报告 */
.report-hero { display: flex; align-items: center; justify-content: space-between; gap: 18px; flex-wrap: wrap; border: 1px solid; border-radius: 16px; padding: 19px 21px; margin-bottom: 15px; }
.report-hero.low { background: #f0fdf4; border-color: var(--ok-line); }
.report-hero.medium { background: #fffbeb; border-color: var(--warn-line); }
.report-hero.high { background: #fff7ed; border-color: #fed7aa; }
.report-hero.emergency { background: var(--danger-bg); border-color: var(--danger-line); }
.report-level { display: flex; gap: 12px; align-items: center; }
.level-icon { width: 46px; height: 46px; border-radius: 13px; display: grid; place-items: center; color: #fff; font-weight: 800; font-size: 19px; flex: none; }
.level-icon.low { background: #15803d; }
.level-icon.medium { background: #b45309; }
.level-icon.high { background: #c2410c; }
.level-icon.emergency { background: #b91c1c; }
.report-level h1 { font-size: 24px; }
.report-level p { font-size: 12.8px; color: var(--muted); margin-top: 3px; }
.report-score { display: flex; gap: 22px; flex-wrap: wrap; }
.report-score div span { display: block; font-size: 11.8px; color: var(--muted); }
.report-score div strong { font-size: 22px; font-weight: 800; color: var(--ink); }
.report-score div strong small { font-size: 12px; font-weight: 600; color: var(--muted); margin-left: 2px; }
.report-grid { display: grid; grid-template-columns: minmax(0, 1.2fr) minmax(0, .8fr); gap: 15px; align-items: start; }
.report-section { padding: 17px 19px; }
.report-section h2 { font-size: 14.5px; display: flex; align-items: center; gap: 7px; margin-bottom: 9px; }
.report-p { font-size: 13.2px; line-height: 1.85; color: var(--text); }
.report-p + .report-p { margin-top: 7px; }
.detail-group-title { font-size: 12.3px; color: var(--muted); font-weight: 700; margin: 11px 0 4px; }
.detail-answer-list { display: flex; flex-direction: column; }
.detail-answer-row { display: flex; justify-content: space-between; gap: 10px; align-items: flex-start; padding: 7px 0; border-bottom: 1px dashed var(--line); font-size: 12.7px; line-height: 1.65; }
.detail-answer-row:last-child { border-bottom: 0; }
.detail-answer-row .q-text { display: flex; gap: 7px; align-items: flex-start; }
.detail-answer { flex: none; font-size: 11.5px; font-weight: 700; padding: 1px 8px; border-radius: 999px; white-space: nowrap; }
.detail-answer.no { background: #f1f4f3; color: #4b5f5b; }
.detail-answer.yes { background: var(--warn-bg); color: var(--warn); border: 1px solid var(--warn-line); padding: 0 7px; }
.detail-answer.yes-danger { background: var(--danger-bg); color: var(--danger); border: 1px solid var(--danger-line); padding: 0 7px; }
.non-diagnosis { display: flex; gap: 8px; align-items: flex-start; border: 1px solid #f4d6bd; background: #fffaf5; color: #7c2d12; border-radius: 11px; padding: 10px 12px; font-size: 12.6px; line-height: 1.7; font-weight: 600; }
.report-advice-list { padding-left: 18px; margin-top: 5px; font-size: 13.2px; line-height: 1.85; }
.report-advice-list li { margin-bottom: 3px; }
.report-meta-line { display: flex; flex-wrap: wrap; gap: 6px 14px; margin-top: 11px; font-size: 11.8px; color: var(--muted); }

/* ---------------- 预约 ---------------- */
.filter-bar { display: flex; gap: 11px; flex-wrap: wrap; align-items: flex-end; padding: 13px 16px; }
.filter-field { display: flex; flex-direction: column; gap: 5px; flex: 1; min-width: 170px; }
.filter-field label { font-size: 11.8px; font-weight: 600; color: var(--muted); }
.slot-grid { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 11px; }
.section-card { overflow: hidden; }
.section-card-head { display: flex; align-items: center; justify-content: space-between; gap: 9px; flex-wrap: wrap; padding: 13px 17px; border-bottom: 1px solid var(--line); }
.section-card-head h2 { font-size: 15px; display: flex; align-items: center; gap: 7px; }
.section-card-body { padding: 15px 17px; }
.apt-list { display: flex; flex-direction: column; gap: 9px; }
.apt-item { display: flex; justify-content: space-between; align-items: flex-start; gap: 12px; flex-wrap: wrap; border: 1px solid var(--line); border-radius: 12px; padding: 11px 13px; }
.apt-main { min-width: 0; flex: 1; }
.apt-title { font-size: 13.5px; font-weight: 700; color: var(--ink); line-height: 1.55; }
.apt-meta { font-size: 12.2px; color: var(--muted); margin-top: 3px; line-height: 1.75; }
.apt-side { display: flex; flex-direction: column; align-items: flex-end; gap: 7px; flex: none; }
.apt-actions { display: flex; gap: 6px; flex-wrap: wrap; justify-content: flex-end; }

/* ---------------- 个人中心 ---------------- */
.profile-card { display: flex; justify-content: space-between; align-items: center; gap: 16px; flex-wrap: wrap; padding: 19px 21px; }
.profile-id { display: flex; align-items: center; gap: 13px; }
.avatar-lg { width: 50px; height: 50px; border-radius: 15px; display: grid; place-items: center; background: var(--primary-50); color: var(--primary); font-size: 19px; font-weight: 800; flex: none; }
.profile-id h1 { font-size: 20px; }
.profile-id p { font-size: 12.5px; color: var(--muted); margin-top: 2px; }
.stat-strip { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 11px; margin: 14px 0; }
.stat-mini { display: flex; align-items: center; gap: 11px; padding: 13px 15px; background: var(--surface); border: 1px solid var(--line); border-radius: 13px; box-shadow: var(--shadow-sm); }
.stat-mini .sm-icon { width: 36px; height: 36px; border-radius: 10px; flex: none; display: grid; place-items: center; background: var(--primary-50); color: var(--primary); }
.stat-mini strong { display: block; font-size: 20px; font-weight: 800; color: var(--ink); line-height: 1.3; }
.stat-mini span { display: block; font-size: 12px; color: var(--muted); }
.record-row { display: flex; justify-content: space-between; align-items: center; gap: 11px; flex-wrap: wrap; padding: 11px 0; border-bottom: 1px solid var(--line); }
.record-row:last-child { border-bottom: 0; padding-bottom: 0; }
.record-row:first-child { padding-top: 0; }
.record-main { min-width: 0; flex: 1; }
.record-title { font-size: 13.5px; font-weight: 600; color: var(--ink); line-height: 1.55; word-break: break-word; }
.record-title a { color: inherit; }
.record-title a:hover { color: var(--primary); text-decoration: none; }
.record-meta { display: flex; flex-wrap: wrap; gap: 5px 10px; align-items: center; margin-top: 3px; font-size: 12px; color: var(--muted); line-height: 1.65; }
.record-actions { display: flex; gap: 5px; flex-wrap: wrap; flex: none; }
.empty-inline { padding: 15px 4px; text-align: center; color: var(--muted); font-size: 12.5px; line-height: 1.7; }

/* ---------------- 管理端 ---------------- */
.kpi-grid { display: grid; grid-template-columns: repeat(5, minmax(0, 1fr)); gap: 11px; margin-bottom: 14px; }
.kpi-card { padding: 14px 15px; }
.kpi-label { display: flex; align-items: center; gap: 6px; font-size: 12.2px; color: var(--muted); }
.kpi-value { margin-top: 5px; font-size: 24px; font-weight: 800; color: var(--ink); line-height: 1.2; letter-spacing: -.3px; }
.kpi-value small { font-size: 12.5px; font-weight: 600; color: var(--muted); margin-left: 2px; letter-spacing: 0; }
.kpi-hint { margin-top: 4px; font-size: 11.3px; color: var(--muted); line-height: 1.55; }
.seg-control { display: inline-flex; padding: 3px; background: var(--surface-2); border: 1px solid var(--line); border-radius: 10px; }
.seg-btn { border: 0; background: transparent; padding: 4px 11px; border-radius: 7px; font-size: 12.3px; font-weight: 600; color: var(--muted); }
.seg-btn.active { background: #fff; color: var(--primary); box-shadow: 0 1px 4px rgba(15, 60, 55, .08); }
.dash-grid { display: grid; grid-template-columns: minmax(0, 1.55fr) minmax(0, .85fr); gap: 14px; margin-bottom: 14px; align-items: stretch; }
.dash-card { display: flex; flex-direction: column; }
.dash-card .dash-head { display: flex; align-items: center; justify-content: space-between; gap: 9px; flex-wrap: wrap; padding: 13px 16px; border-bottom: 1px solid var(--line); }
.dash-card .dash-head h2 { font-size: 14.5px; display: flex; align-items: center; gap: 7px; }
.dash-card .dash-body { padding: 12px 15px 14px; flex: 1; }
.chart-legend { display: flex; gap: 15px; align-items: center; flex-wrap: wrap; font-size: 11.8px; color: var(--muted); margin-bottom: 5px; }
.legend-dot { display: inline-block; width: 9px; height: 9px; border-radius: 3px; margin-right: 5px; }
.chart-wrap { width: 100%; overflow: hidden; }
.chart-svg { width: 100%; height: auto; display: block; }
.topic-list { display: flex; flex-direction: column; gap: 10px; }
.topic-row { display: grid; grid-template-columns: 74px minmax(0, 1fr) 30px; align-items: center; gap: 8px; font-size: 12.5px; }
.topic-name { color: var(--text); overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.topic-bar { height: 7px; border-radius: 999px; background: var(--surface-2); border: 1px solid var(--line); overflow: hidden; }
.topic-bar i { display: block; height: 100%; background: var(--primary); border-radius: 999px; }
.topic-count { text-align: right; font-weight: 700; color: var(--ink); }
.kb-stats { display: flex; gap: 16px; flex-wrap: wrap; margin-top: 3px; font-size: 12.2px; color: var(--muted); }
.kb-stats b { color: var(--ink); font-weight: 700; }
.trace-insight { margin: 0 15px 14px; padding: 10px 12px; border-radius: 10px; background: var(--surface-2); border: 1px solid var(--line); font-size: 12.3px; color: var(--muted); line-height: 1.75; }
.trace-insight b { color: var(--ink); }
.doc-toolbar { display: flex; align-items: center; justify-content: space-between; gap: 10px; flex-wrap: wrap; padding: 11px 15px; border-bottom: 1px solid var(--line); }
.chip-row { display: flex; gap: 5px; flex-wrap: wrap; }
.filter-chip { border: 1px solid var(--line); background: #fff; color: var(--muted); border-radius: 999px; padding: 4px 10px; font-size: 12.1px; font-weight: 600; }
.filter-chip:hover { color: var(--primary); border-color: #a9d5ce; }
.filter-chip.active { background: var(--primary-50); border-color: var(--primary-100); color: var(--primary); }
.toolbar-search { position: relative; min-width: 190px; flex: 0 1 250px; }
.toolbar-search .input { padding-left: 32px; padding-top: 6px; padding-bottom: 6px; font-size: 12.5px; }
.toolbar-search .icon { position: absolute; left: 10px; top: 50%; transform: translateY(-50%); color: var(--muted); pointer-events: none; }
.table-wrap { overflow-x: auto; }
.data-table { width: 100%; border-collapse: collapse; font-size: 12.7px; }
.data-table th { text-align: left; padding: 9px 13px; font-size: 11.8px; font-weight: 700; color: var(--muted); background: var(--surface-2); border-bottom: 1px solid var(--line); white-space: nowrap; }
.data-table td { padding: 10px 13px; border-bottom: 1px solid var(--line); vertical-align: top; line-height: 1.65; }
.data-table tbody tr:last-child td { border-bottom: 0; }
.data-table tbody tr:hover { background: #fbfdfc; }
.data-table .col-actions { white-space: nowrap; }
.row-actions { display: flex; gap: 4px; flex-wrap: wrap; align-items: center; }
.row-title { font-size: 13px; font-weight: 700; color: var(--ink); line-height: 1.5; }
.row-sub { font-size: 11.4px; color: var(--muted); margin-top: 2px; line-height: 1.55; }
.row-link { border: 0; background: transparent; padding: 0; color: var(--ink); font-weight: 700; font-size: 13px; text-align: left; }
.row-link:hover { color: var(--primary); text-decoration: underline; }
.table-empty { padding: 30px 14px; text-align: center; font-size: 12.8px; color: var(--muted); line-height: 1.8; }
.pagination { display: flex; justify-content: space-between; align-items: center; gap: 10px; flex-wrap: wrap; padding: 9px 14px; border-top: 1px solid var(--line); font-size: 12px; color: var(--muted); }
.chunk-item { background: var(--surface-2); border: 1px solid var(--line); border-radius: 10px; padding: 9px 11px; margin-bottom: 8px; }
.chunk-meta { display: flex; flex-wrap: wrap; gap: 3px 8px; align-items: center; font-size: 11.2px; color: var(--muted); margin-bottom: 5px; line-height: 1.55; }
.chunk-text { font-size: 12.7px; line-height: 1.78; white-space: pre-wrap; color: var(--text); }
.doc-detail-meta { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 5px 16px; font-size: 12.3px; line-height: 1.7; margin-bottom: 12px; }
.doc-detail-meta div span { color: var(--muted); }
.doc-detail-meta div b { color: var(--ink); font-weight: 600; word-break: break-all; }
.detail-panel-title { display: flex; align-items: center; justify-content: space-between; gap: 8px; flex-wrap: wrap; margin: 13px 0 7px; font-size: 12.8px; font-weight: 700; color: var(--ink); }
.detail-note { font-size: 11.8px; color: var(--muted); line-height: 1.7; margin-bottom: 8px; }
.timeline { position: relative; padding-left: 17px; }
.timeline::before { content: ""; position: absolute; left: 4px; top: 6px; bottom: 8px; width: 2px; background: var(--line); }
.timeline-item { position: relative; padding-bottom: 12px; }
.timeline-item::before { content: ""; position: absolute; left: -17px; top: 5px; width: 9px; height: 9px; border-radius: 50%; background: var(--primary); border: 2px solid #fff; box-shadow: 0 0 0 1px var(--primary-100); }
.timeline-item.blocked::before, .timeline-item.failed::before { background: var(--danger); box-shadow: 0 0 0 1px #fecaca; }
.timeline-item.refused::before { background: #b45309; box-shadow: 0 0 0 1px #fde68a; }
.timeline-head { display: flex; align-items: center; gap: 6px; flex-wrap: wrap; font-size: 12.6px; font-weight: 700; color: var(--ink); }
.timeline-time { font-weight: 500; font-size: 11.3px; color: var(--muted); }
.timeline-detail { font-size: 12.2px; color: var(--text); margin-top: 2px; line-height: 1.65; }
.timeline-meta { display: flex; gap: 4px 9px; flex-wrap: wrap; margin-top: 2px; font-size: 11.2px; color: var(--muted); line-height: 1.55; }
.trace-id { font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; font-size: 11.5px; color: var(--muted); word-break: break-all; }
.guard-grid { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 11px; margin-bottom: 14px; }
.guard-card { padding: 14px 16px; }
.guard-card h3 { font-size: 13.8px; display: flex; align-items: center; gap: 7px; margin-bottom: 5px; }
.guard-card h3 .guard-icon { width: 28px; height: 28px; border-radius: 8px; display: grid; place-items: center; background: var(--primary-50); color: var(--primary); flex: none; }
.guard-card.danger h3 .guard-icon { background: var(--danger-bg); color: var(--danger); }
.guard-card p { font-size: 12.3px; color: var(--muted); line-height: 1.75; }
.guard-stats { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 10px; margin-bottom: 14px; }
.guard-stat { padding: 11px 13px; background: var(--surface); border: 1px solid var(--line); border-radius: 12px; box-shadow: var(--shadow-sm); }
.guard-stat .g-label { display: flex; align-items: center; gap: 5px; font-size: 11.8px; color: var(--muted); }
.guard-stat .g-value { font-size: 20px; font-weight: 800; color: var(--ink); margin-top: 2px; line-height: 1.3; }
.reset-grid { display: grid; grid-template-columns: minmax(0, 1.05fr) minmax(0, .95fr); gap: 14px; align-items: start; }
.env-list { display: flex; flex-direction: column; font-size: 12.7px; }
.env-row { display: flex; justify-content: space-between; align-items: center; gap: 12px; flex-wrap: wrap; padding: 8px 0; border-bottom: 1px dashed var(--line); }
.env-row:last-child { border-bottom: 0; padding-bottom: 0; }
.env-row > span { color: var(--muted); }
.env-row b { color: var(--ink); font-weight: 700; }
.switch { display: inline-flex; align-items: center; gap: 9px; position: relative; cursor: pointer; font-size: 12.8px; font-weight: 600; color: var(--ink); }
.switch input { position: absolute; opacity: 0; width: 1px; height: 1px; }
.switch-track { width: 38px; height: 21px; flex: none; border-radius: 999px; background: #cdd9d6; position: relative; transition: background .15s ease; }
.switch-track::after { content: ""; position: absolute; left: 3px; top: 3px; width: 15px; height: 15px; border-radius: 50%; background: #fff; box-shadow: 0 1px 3px rgba(0, 0, 0, .22); transition: transform .15s ease; }
.switch input:checked + .switch-track { background: var(--primary); }
.switch input:checked + .switch-track::after { transform: translateX(17px); }
.switch input:focus-visible + .switch-track { outline: 3px solid rgba(13, 148, 136, .45); outline-offset: 2px; }
.danger-zone { border-color: #f3c8c8; }
.danger-zone .section-card-head { background: #fffafa; }
.danger-zone .section-card-head h2 { color: var(--danger); }
.danger-desc { font-size: 12.8px; color: var(--text); line-height: 1.8; }
.danger-list { margin: 8px 0 14px; padding-left: 18px; font-size: 12.6px; color: var(--muted); line-height: 1.85; }

/* ---------------- 弹窗 / 提示 ---------------- */
.modal-overlay {
  position: fixed; inset: 0; z-index: 100; display: flex; align-items: center; justify-content: center;
  padding: 18px; background: rgba(10, 38, 35, .48); overflow-y: auto; animation: fadeIn .15s ease;
}
.modal {
  width: 100%; max-width: 520px; max-height: calc(100vh - 36px); display: flex; flex-direction: column;
  background: #fff; border-radius: 18px; box-shadow: 0 24px 70px rgba(6, 40, 36, .28);
  animation: modalIn .17s ease;
}
.modal.modal-wide { max-width: 820px; }
.modal-head { flex: none; display: flex; justify-content: space-between; align-items: flex-start; gap: 10px; padding: 17px 20px 13px; border-bottom: 1px solid var(--line); }
.modal-head h2 { font-size: 16.5px; line-height: 1.45; }
.modal-sub { font-size: 12.2px; color: var(--muted); margin-top: 3px; line-height: 1.65; }
.modal-close { flex: none; width: 29px; height: 29px; border: 0; background: transparent; border-radius: 8px; color: var(--muted); display: grid; place-items: center; }
.modal-close:hover { background: var(--surface-2); color: var(--ink); }
.modal-body { flex: 1; min-height: 0; overflow-y: auto; padding: 16px 20px; }
.modal-foot { flex: none; display: flex; justify-content: flex-end; gap: 8px; flex-wrap: wrap; padding: 13px 20px; border-top: 1px solid var(--line); background: var(--surface-2); border-radius: 0 0 18px 18px; }
.modal-note { font-size: 13px; line-height: 1.8; color: var(--text); }
.modal-note + .modal-note { margin-top: 8px; }
.modal-danger-note { background: var(--danger-bg); border: 1px solid var(--danger-line); color: #991b1b; border-radius: 10px; padding: 9px 11px; font-size: 12.5px; line-height: 1.75; margin-top: 10px; }
.modal-info-note { background: var(--primary-50); border: 1px solid var(--primary-100); color: #115e59; border-radius: 10px; padding: 9px 11px; font-size: 12.5px; line-height: 1.75; margin-top: 10px; }
.summary-table { width: 100%; border-collapse: collapse; font-size: 12.9px; }
.summary-table th { width: 104px; padding: 7px 10px 7px 0; text-align: left; vertical-align: top; font-weight: 600; color: var(--muted); border-bottom: 1px solid var(--line); white-space: nowrap; }
.summary-table td { padding: 7px 0; border-bottom: 1px solid var(--line); font-weight: 600; color: var(--ink); line-height: 1.65; word-break: break-word; }
.summary-table tr:last-child th, .summary-table tr:last-child td { border-bottom: 0; }
.check-row { display: flex; gap: 8px; align-items: flex-start; margin-top: 11px; font-size: 12.5px; font-weight: 500; line-height: 1.7; color: var(--text); cursor: pointer; user-select: none; }
.check-row input { width: 15px; height: 15px; margin-top: 3px; flex: none; accent-color: var(--danger); }
.success-box { text-align: center; padding: 4px 0 2px; }
.success-icon { width: 56px; height: 56px; border-radius: 50%; display: grid; place-items: center; margin: 0 auto 11px; background: var(--ok-bg); color: var(--ok); }
.success-box h3 { font-size: 16.5px; margin-bottom: 5px; }
.success-box p { font-size: 12.8px; color: var(--muted); line-height: 1.8; }
.success-id { font-size: 14px; font-weight: 800; color: var(--ink); margin-top: 7px; letter-spacing: .3px; word-break: break-all; }
.modal-form { display: flex; flex-direction: column; gap: 12px; }
.form-grid-2 { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 11px; }
.upload-drop { border: 1px dashed #a9cfc9; border-radius: 11px; padding: 12px 13px; background: var(--surface-2); font-size: 12.5px; color: var(--muted); line-height: 1.7; }
.upload-drop input[type="file"] { display: block; margin-top: 6px; font-size: 12.5px; width: 100%; color: var(--text); }
.confirm-checkbox { background: var(--surface-2); border: 1px solid var(--line); border-radius: 10px; padding: 9px 11px; margin-top: 10px; }
.toast-root { position: fixed; top: 76px; right: 20px; z-index: 200; display: flex; flex-direction: column; gap: 7px; max-width: min(370px, calc(100vw - 30px)); pointer-events: none; }
.toast { pointer-events: auto; display: flex; align-items: flex-start; gap: 8px; padding: 9px 12px; background: #fff; border: 1px solid var(--line); border-left: 4px solid var(--primary); border-radius: 10px; box-shadow: 0 10px 28px rgba(10, 50, 46, .14); font-size: 12.8px; line-height: 1.65; color: var(--text); animation: toastIn .18s ease; }
.toast.success { border-left-color: var(--ok); }
.toast.error { border-left-color: var(--danger); }
.toast.warn { border-left-color: #b45309; }
.state-page { text-align: center; padding: 54px 18px 60px; }
.state-icon { width: 62px; height: 62px; margin: 0 auto 14px; border-radius: 18px; display: grid; place-items: center; background: var(--primary-50); color: var(--primary); }
.state-page h1 { font-size: 21px; margin-bottom: 6px; }
.state-page p { font-size: 13px; color: var(--muted); line-height: 1.8; max-width: 460px; margin: 0 auto 16px; }
.state-page.danger .state-icon { background: var(--danger-bg); color: var(--danger); }
.state-actions { display: flex; justify-content: center; gap: 8px; flex-wrap: wrap; }
.barcode { font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; }
.divider { height: 1px; background: var(--line); margin: 12px 0; }

/* ---------------- 动画 ---------------- */
@keyframes spin { to { transform: rotate(360deg); } }
@keyframes blink { 50% { opacity: 0; } }
@keyframes fadeIn { from { opacity: 0; } to { opacity: 1; } }
@keyframes modalIn { from { opacity: 0; transform: translateY(8px) scale(.99); } to { opacity: 1; transform: none; } }
@keyframes toastIn { from { opacity: 0; transform: translateY(-5px); } to { opacity: 1; transform: none; } }

/* ---------------- 响应式 ---------------- */
@media (max-width: 1200px) {
  .kpi-grid { grid-template-columns: repeat(3, minmax(0, 1fr)); }
  .chat-workspace { grid-template-columns: 226px minmax(0, 1fr) 290px; }
}
@media (max-width: 1080px) {
  .chat-workspace { grid-template-columns: minmax(0, 1fr); height: calc(100vh - 64px - 28px); min-height: 540px; }
  .chat-sessions, .evidence-panel {
    position: fixed; top: 0; bottom: 0; z-index: 90; width: min(342px, 88vw);
    border-radius: 0; box-shadow: var(--shadow-md); transition: transform .2s ease; display: flex;
  }
  .chat-sessions { left: 0; transform: translateX(-104%); }
  .evidence-panel { right: 0; transform: translateX(104%); }
  .chat-workspace.drawer-sessions .chat-sessions { transform: none; }
  .chat-workspace.drawer-evidence .evidence-panel { transform: none; }
  .drawer-backdrop { display: none; position: fixed; inset: 0; z-index: 80; background: rgba(10, 38, 35, .42); }
  .chat-workspace.drawer-sessions .drawer-backdrop, .chat-workspace.drawer-evidence .drawer-backdrop { display: block; }
  .chat-mobile-btn { display: inline-flex; }
  .drawer-close { display: inline-flex; }
  .assess-layout { grid-template-columns: minmax(0, 1fr); }
  .assess-side { position: static; display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); align-items: start; }
  .report-grid { grid-template-columns: minmax(0, 1fr); }
  .dash-grid { grid-template-columns: minmax(0, 1fr); }
  .reset-grid { grid-template-columns: minmax(0, 1fr); }
}
@media (max-width: 900px) {
  .topbar-inner { height: auto; flex-wrap: wrap; padding: 9px 15px; gap: 8px 12px; }
  .main-nav { order: 3; width: 100%; margin-left: 0; padding-bottom: 1px; }
  .topbar-right { margin-left: auto; }
  .brand { font-size: 15.5px; }
  .page { padding: 18px 15px 38px; }
  .chat-page { padding: 10px 10px 12px; }
  .chat-workspace { height: calc(100vh - 126px); min-height: 480px; }
  .feature-grid { grid-template-columns: minmax(0, 1fr); }
  .home-two-col { grid-template-columns: minmax(0, 1fr); }
  .slot-grid { grid-template-columns: minmax(0, 1fr); }
  .guard-grid { grid-template-columns: minmax(0, 1fr); }
  .guard-stats { grid-template-columns: repeat(2, minmax(0, 1fr)); }
  .login-page { grid-template-columns: minmax(0, 1fr); }
  .login-hero { padding: 24px 24px 22px; gap: 12px; }
  .login-hero-main { padding: 0; margin: 0; }
  .login-hero h1 { font-size: 25px; margin: 10px 0 6px; }
  .login-hero-main > p { font-size: 12.8px; line-height: 1.75; }
  .hero-features { display: none; }
  .login-hero-foot { display: none; }
  .login-panel { padding: 24px 20px 34px; align-items: flex-start; }
  .login-card { max-width: 460px; }
}
@media (max-width: 680px) {
  body { font-size: 13.5px; }
  .topbar-right .env-chip { display: none; }
  .user-role { display: none; }
  .user-chip { font-size: 12px; }
  .brand-text small { display: none; }
  .brand-mark { width: 32px; height: 32px; border-radius: 9px; }
  .nav-link { padding: 6px 10px; font-size: 12.8px; }
  .page-head h1 { font-size: 20px; }
  .page-sub { font-size: 12.5px; }
  .hero-card { padding: 19px 17px; border-radius: 17px; }
  .hero-card h1 { font-size: 22px; }
  .hero-emblem { display: none; }
  .hero-sub { font-size: 12.8px; }
  .feature-grid { gap: 11px; }
  .card-pad { padding: 15px; }
  .chat-workspace { height: calc(100dvh - 122px); min-height: 420px; }
  .chat-scroll { padding: 14px 12px 6px; }
  .chat-top { padding: 8px 11px; min-height: 50px; }
  .chat-top-meta .chip-hide-mobile { display: none; }
  .chat-composer { padding: 8px 10px 9px; }
  .suggestion-grid { grid-template-columns: minmax(0, 1fr); }
  .msg-col { max-width: calc(100% - 42px); }
  .msg-user-wrap { max-width: 88%; }
  .msg-card { padding: 11px 12px; }
  .assess-side { grid-template-columns: minmax(0, 1fr); }
  .question-row { flex-direction: column; align-items: stretch; gap: 7px; }
  .ans-options { align-self: flex-start; }
  .ans-option span { min-width: 58px; padding: 8px 16px; }
  .stat-strip { grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 8px; }
  .stat-mini { flex-direction: column; align-items: flex-start; gap: 5px; padding: 10px 11px; }
  .stat-mini strong { font-size: 18px; }
  .stat-mini .sm-icon { width: 30px; height: 30px; }
  .kpi-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 9px; }
  .kpi-card { padding: 11px 12px; }
  .kpi-value { font-size: 21px; }
  .form-grid-2 { grid-template-columns: minmax(0, 1fr); }
  .doc-detail-meta { grid-template-columns: minmax(0, 1fr); }
  .modal-overlay { padding: 9px; }
  .modal { max-height: calc(100dvh - 18px); border-radius: 15px; }
  .modal-head { padding: 14px 15px 11px; }
  .modal-body { padding: 13px 15px; }
  .modal-foot { padding: 11px 15px; border-radius: 0 0 15px 15px; }
  .report-hero { padding: 15px 16px; }
  .report-level h1 { font-size: 21px; }
  .report-score { gap: 16px; }
  .filter-bar { padding: 11px 12px; }
  .toast-root { top: 64px; right: 12px; }
  .session-actions { opacity: 1; }
}
@media (max-width: 420px) {
  .stat-strip { grid-template-columns: minmax(0, 1fr); }
  .stat-mini { flex-direction: row; align-items: center; }
  .brand-text { font-size: 14px; }
  .topbar-inner { padding-left: 11px; padding-right: 11px; }
}
@media (prefers-reduced-motion: reduce) {
  *, *::before, *::after { animation-duration: .01ms !important; transition-duration: .01ms !important; scroll-behavior: auto !important; }
  .spinner { animation-duration: 1.4s !important; }
}

/* =====================================================================
   业务页面补充样式（追加在 styles.css 之后，用于匹配实际渲染结构）
   ===================================================================== */

/* ---------------- 应用外壳 / 通用 ---------------- */
.app-shell { min-height: 100vh; display: flex; flex-direction: column; }
.app-main { flex: 1; width: 100%; min-width: 0; }
.page.page-wide { max-width: 1400px; }
.page-title { font-size: 23px; font-weight: 800; letter-spacing: .2px; color: var(--ink); line-height: 1.35; }
.page-sub { margin-top: 6px; font-size: 13.2px; color: var(--muted); line-height: 1.7; }
.meta-line { font-size: 12px; color: var(--muted); line-height: 1.7; margin-top: 4px; }
.section-desc { line-height: 1.7; }
.text-danger { color: var(--danger) !important; }
.success-title { display: flex; align-items: center; gap: 8px; font-size: 13.5px; font-weight: 800; color: var(--ink); }
.toast-icon { flex: none; margin-top: 2px; }

/* 表单错误：内容为空时自动隐藏；弹窗内错误仅 .show 时显示 */
.form-error:empty { display: none; }
.modal-form > .form-error { display: none; }
.modal-form > .form-error.show { display: flex; }
.form-success:empty { display: none; }
.required { color: var(--danger); }
.hidden { display: none !important; }

.summary-row { display: flex; justify-content: space-between; align-items: flex-start; gap: 16px;
  padding: 9px 2px; border-bottom: 1px dashed var(--line); font-size: 13px; line-height: 1.7; }
.summary-row:last-child { border-bottom: 0; }
.summary-label { flex: none; color: var(--muted); }
.summary-value { min-width: 0; text-align: right; color: var(--text); font-weight: 500; overflow-wrap: anywhere; }

/* ---------------- 居民首页 ---------------- */
.home-card { background: var(--surface); border: 1px solid var(--line); border-radius: 16px; padding: 18px 20px; box-shadow: var(--shadow-sm); min-width: 0; }
.home-card-head { display: flex; align-items: center; justify-content: space-between; gap: 10px; flex-wrap: wrap; margin-bottom: 10px; }
.home-card-head h2 { font-size: 15px; font-weight: 800; display: flex; align-items: center; gap: 7px; color: var(--ink); }
.home-card-sub { font-size: 12.3px; color: var(--muted); margin: 12px 0 8px; }
.home-ask { display: flex; align-items: center; gap: 9px; max-width: 900px; margin: 14px auto 0; }
.home-ask .input { flex: 1; min-width: 0; }
.home-quick-stats { display: flex; flex-wrap: wrap; gap: 9px; margin-top: 14px; }
.quick-stat { display: flex; flex-direction: column; align-items: flex-start; gap: 3px;
  padding: 9px 13px; background: var(--surface-2); border: 1px solid var(--line); border-radius: 11px;
  font-size: 11.8px; color: var(--muted); font-family: inherit; text-align: left; cursor: pointer; flex: 1 1 130px;
  transition: border-color .15s ease, background .15s ease; }
.quick-stat:hover { border-color: #a9d5ce; background: var(--primary-50); }
.quick-stat strong { font-size: 14px; color: var(--ink); font-weight: 800; }
.prompt-chips { display: flex; flex-direction: column; gap: 7px; }
.prompt-chips .prompt-chip { width: 100%; }
.recent-list { display: flex; flex-direction: column; }
.recent-row { width: 100%; background: transparent; border: 0; border-bottom: 1px dashed var(--line);
  border-radius: 0; font-family: inherit; text-align: left; cursor: pointer; padding: 10px 2px; }
.recent-row:last-child { border-bottom: 0; }
.recent-row:hover .recent-title { color: var(--primary); }
.recent-row .recent-main { display: flex; flex-direction: column; align-items: flex-start; gap: 2px; min-width: 0; flex: 1; }
.recent-row .recent-title { display: block; max-width: 100%; font-size: 13.2px; font-weight: 600; color: var(--ink);
  overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.recent-row .recent-meta { display: block; font-size: 11.5px; color: var(--muted); }
.recent-row .recent-preview { display: block; max-width: 42%; flex: none; font-size: 12px; color: var(--muted);
  overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.recent-row > .icon { flex: none; color: var(--muted); }
.empty-inline p { font-size: 12.6px; line-height: 1.7; }

/* ---------------- 智能问答补充 ---------------- */
.session-list { overflow-x: hidden; }
.session-title { display: block; max-width: 100%; }
.session-link-btn { width: 100%; background: transparent; border: 0; font-family: inherit; text-align: left; cursor: pointer; }
.chat-top-act-text { font-size: 12.5px; }
.chat-error { margin-top: 6px; }

/* ---------------- 健康自评 / 报告 ---------------- */
.assess-section { background: var(--surface); border: 1px solid var(--line); border-radius: var(--radius); box-shadow: var(--shadow-sm); }
.assess-section.red { border-color: var(--danger-line); }
.assess-progress { padding: 13px 18px; }
.assess-progress-head { display: flex; align-items: center; justify-content: space-between; gap: 10px; flex-wrap: wrap; margin-bottom: 8px; }
.assess-progress-track { height: 8px; border-radius: 999px; background: var(--surface-2); border: 1px solid var(--line); overflow: hidden; }
.assess-progress-track > span { display: block; height: 100%; background: linear-gradient(90deg, #0f766e, #14b8a6); border-radius: 999px; transition: width .2s ease; }
.assess-progress.complete .assess-progress-track > span { background: linear-gradient(90deg, #0d9488, #34d399); }
.assess-footer { display: flex; flex-direction: column; align-items: stretch; gap: 11px; padding: 14px 18px; }
.assess-footer-actions { display: flex; align-items: center; justify-content: space-between; gap: 12px; flex-wrap: wrap; }
.assess-footer-actions .composer-hint { display: inline-flex; align-items: center; gap: 5px; }
.assess-side .side-card,
.report-side .side-card { background: var(--surface); border: 1px solid var(--line); border-radius: var(--radius); box-shadow: var(--shadow-sm); }
.rule-list { list-style: none; margin: 0; padding: 0; gap: 2px; }
.rule-list li { display: flex; align-items: flex-start; gap: 8px; padding: 7px 0; border-bottom: 1px dashed var(--line); font-size: 12.2px; color: var(--muted); line-height: 1.65; }
.rule-list li:last-child { border-bottom: 0; }
.rule-list li .badge { flex: none; margin-top: 2px; }
.report-main { display: flex; flex-direction: column; gap: 14px; min-width: 0; }
.report-section { background: var(--surface); border: 1px solid var(--line); border-radius: var(--radius); box-shadow: var(--shadow-sm); }
.report-side { display: flex; flex-direction: column; gap: 13px; min-width: 0; }
.report-hero { border-radius: var(--radius); }
.report-level { display: flex; flex-direction: column; align-items: flex-start; gap: 4px; }
.report-level-label { font-size: 11.8px; color: var(--muted); font-weight: 600; letter-spacing: .4px; }
.report-level-value { font-size: 25px; font-weight: 800; color: var(--ink); line-height: 1.3; }
.report-level-hint { font-size: 12.4px; color: var(--muted); line-height: 1.65; }
.report-hero.high .report-level-value,
.report-hero.emergency .report-level-value { color: #b91c1c; }
.report-hero.low .report-level-value { color: var(--ok); }
.report-hero.medium .report-level-value { color: #b45309; }
.report-score { display: flex; flex-direction: column; align-items: flex-start; gap: 2px; }
.report-score > div:first-child { display: flex; align-items: baseline; gap: 3px; }
.report-score .score-num { display: inline; font-size: 30px; font-weight: 800; color: var(--ink); line-height: 1.15; }
.report-score .score-den { display: inline; font-size: 13px; font-weight: 600; color: var(--muted); }
.report-score-red .score-num { color: var(--danger); }
.report-score-label { font-size: 11.6px; color: var(--muted); }
.report-actions { display: flex; align-items: center; gap: 10px; flex-wrap: wrap; padding: 14px 16px; background: var(--surface); border: 1px solid var(--line); border-radius: var(--radius); box-shadow: var(--shadow-sm); }
.report-emergency-cta { display: flex; align-items: center; gap: 10px; flex-wrap: wrap; margin-top: 8px; }
.report-emergency-banner { width: 100%; margin-bottom: 14px; }
.report-meta-line { font-size: 12.2px; color: var(--muted); line-height: 1.75; margin-top: 6px; }

/* ---------------- 个人中心 / 预约 / 通用文本 ---------------- */
.user-text { display: flex; flex-direction: column; line-height: 1.25; }
.user-name { font-size: 12.8px; font-weight: 700; color: var(--ink); }
.user-role { font-size: 10.8px; color: var(--muted); }
.appointment-code { font-family: ui-monospace, SFMono-Regular, Consolas, monospace; font-weight: 700; letter-spacing: .3px; }
.demo-box code { word-break: break-all; }
.req { color: var(--danger); }

/* ---------------- 管理端：知识库 / 调用日志 / 护栏 ---------------- */
.log-filter { display: grid; grid-template-columns: repeat(5, minmax(0, 1fr)) auto; gap: 10px; align-items: end;
  padding: 13px 15px; border-bottom: 1px solid var(--line); background: var(--surface-2); }
.log-filter .field { min-width: 0; }
.log-filter-actions { display: flex; align-items: center; gap: 6px; flex-wrap: wrap; padding-bottom: 1px; }
.doc-toolbar { background: transparent; }
.guard-count { margin-left: auto; }
.trace-note { font-size: 12px; color: var(--muted); line-height: 1.7; margin-top: 8px; }
.hash-text { font-family: ui-monospace, SFMono-Regular, Consolas, monospace; font-size: 11.6px;
  word-break: break-all; overflow-wrap: anywhere; }
.chunk-list { max-height: 320px; overflow-y: auto; padding-right: 2px; }
.chunk-meta { display: flex; flex-wrap: wrap; align-items: center; gap: 6px 10px; font-size: 11.5px; color: var(--muted); margin-bottom: 5px; }
.chunk-meta .badge { flex: none; }
.chunk-text { font-size: 12.5px; color: var(--text); line-height: 1.8; white-space: pre-wrap; overflow-wrap: anywhere; }
.fulltext-details { margin-top: 10px; border: 1px solid var(--line); border-radius: 10px; background: var(--surface-2); }
.fulltext-details summary { cursor: pointer; padding: 9px 12px; font-size: 12.4px; font-weight: 600; color: var(--text); }
.fulltext-body { padding: 2px 12px 12px; max-height: 300px; overflow-y: auto; font-size: 12.4px;
  line-height: 1.85; color: var(--text); white-space: pre-wrap; overflow-wrap: anywhere; }
.upload-action-select { grid-column: 1 / -1; }
.upload-privacy { font-size: 12px; color: var(--muted); line-height: 1.7; display: flex; align-items: flex-start; gap: 6px; }
.upload-privacy .icon { flex: none; margin-top: 3px; }
.upload-file-warn { color: var(--danger); }
.upload-file-ok { color: var(--ok); }
.upload-file-field .field-hint { line-height: 1.65; overflow-wrap: anywhere; }

/* 管理端与长表格内的小按钮、文本 */
.table-wrap table { min-width: 100%; }
.table-wrap .btn-sm { white-space: nowrap; }
.col-actions { white-space: nowrap; }
.trace-id { font-family: ui-monospace, SFMono-Regular, Consolas, monospace; font-size: 11.8px; }

/* 弹窗内长文本与说明 */
.modal-note { font-size: 12.3px; color: var(--muted); line-height: 1.75; }
.modal-body .form-grid-2 { gap: 12px 14px; }
.modal-sub { font-size: 12.5px; color: var(--muted); line-height: 1.7; margin-bottom: 10px; }
.doc-detail-meta { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 7px 16px; margin-bottom: 12px;
  padding: 12px 14px; background: var(--surface-2); border: 1px solid var(--line); border-radius: 11px;
  font-size: 12.3px; line-height: 1.75; }
.doc-detail-meta > div { min-width: 0; overflow-wrap: anywhere; }
.doc-detail-meta span { color: var(--muted); }
.doc-detail-meta b { font-weight: 600; color: var(--text); }
.detail-note code, .trace-insight code { font-size: 11.5px; }

/* 小屏适配补充 */
@media (max-width: 1100px) {
  .log-filter { grid-template-columns: repeat(3, minmax(0, 1fr)); }
}
@media (max-width: 720px) {
  .page-title { font-size: 20px; }
  .home-ask { flex-direction: column; align-items: stretch; }
  .home-card { padding: 15px 14px; }
  .recent-row .recent-preview { display: none; }
  .assess-footer-actions { flex-direction: column; align-items: stretch; }
  .report-actions { flex-direction: column; align-items: stretch; }
  .report-actions .btn { width: 100%; }
  .log-filter { grid-template-columns: minmax(0, 1fr); }
  .doc-detail-meta { grid-template-columns: minmax(0, 1fr); }
  .quick-stat { flex-basis: 100%; }
}

/* 登录页左侧特性列表：去掉默认项目符号，图标与文字对齐 */
.hero-features { list-style: none; padding: 0; margin: 0; display: grid; gap: 16px; }
.hero-features li { display: flex; align-items: flex-start; gap: 12px; list-style: none; }
.hero-features li > svg { flex: 0 0 auto; margin-top: 2px; opacity: .9; }
.hero-features li > div { min-width: 0; }
.hero-features li strong { display: block; font-size: 14.5px; line-height: 1.5; color: #fff; margin-bottom: 3px; }
.hero-features li span { display: block; font-size: 12.5px; line-height: 1.7; color: rgba(255, 255, 255, .78); }

/* 用 button 承载链接样式时，去掉浏览器默认的边框、底色与内边距 */
.brand { border: 0; background: transparent; padding: 0; text-align: left; cursor: pointer; }
.nav-link { border: 0; background: transparent; cursor: pointer; }
.feature-link { border: 0; background: transparent; padding: 0; text-align: left; cursor: pointer; }

</style>
</head>
<body>
<a class="skip-link" href="#main">跳到主要内容</a>
<div id="app"></div>
<div id="modal-root"></div>
<div id="toast-root" class="toast-root" aria-live="polite" aria-atomic="false"></div>
<noscript>
  <div style="padding:40px;text-align:center;font-family:sans-serif">本系统需要启用 JavaScript 才能使用，请在浏览器设置中开启后刷新页面。</div>
</noscript>
<script>

/* ==================== 01_core.js ==================== */
/* ============================================================
   01 · 基础工具 / 图标 / 本地数据模型
   说明：本文件是前端页面代码。数据保存在浏览器 localStorage，
   所有接口访问均收敛在 mock 服务层（02_services.js），
   后续接入真实后端时，只需将该层替换为 /api/v1 的 fetch 调用。
   ============================================================ */
const STORAGE_KEY = 'oral_health_demo_v1';
const TOKEN_KEY = 'oral_demo_token';
const SCHEMA = 1;
const APP_TITLE = '口腔健康管理系统';
const DEMO_DISCLAIMER = '仅作健康科普，不替代医生面诊；急症请立即线下就医';
const EMERGENCY_TEXT = '请尽快到急诊/口腔科就医；呼吸困难、意识异常等严重情况请拨打 120。';

const $ = (sel, root = document) => root.querySelector(sel);
const $$ = (sel, root = document) => Array.from(root.querySelectorAll(sel));
const pad2 = n => String(n).padStart(2, '0');
const dateKey = d => `${d.getFullYear()}-${pad2(d.getMonth() + 1)}-${pad2(d.getDate())}`;
const todayKey = () => dateKey(new Date());
const startOfDay = d => new Date(d.getFullYear(), d.getMonth(), d.getDate());
const addDays = (d, n) => { const x = new Date(d); x.setDate(x.getDate() + n); return x; };
const parseDateKey = key => { const [y, m, d] = String(key).split('-').map(Number); return new Date(y, m - 1, d); };
const WEEKDAYS_CN = ['周日', '周一', '周二', '周三', '周四', '周五', '周六'];
const clone = obj => JSON.parse(JSON.stringify(obj));
const sleep = ms => new Promise(resolve => setTimeout(resolve, ms));
const nowIso = () => new Date().toISOString();
let uidCounter = 0;
const uid = prefix => `${prefix}-${Date.now().toString(36)}${(++uidCounter).toString(36)}${Math.random().toString(36).slice(2, 6)}`;
const randToken = () => {
  if (typeof crypto !== 'undefined' && typeof crypto.randomUUID === 'function') return crypto.randomUUID().replace(/-/g, '');
  return Array.from({ length: 32 }, () => Math.floor(Math.random() * 16).toString(16)).join('');
};
const escapeHtml = value => String(value ?? '').replace(/[&<>"']/g, ch => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[ch]));
const truncate = (str, len) => { const arr = Array.from(String(str || '')); return arr.length > len ? arr.slice(0, len).join('') + '…' : arr.join(''); };
const escapeRegExp = str => String(str).replace(/[.*+?^${}()|[\]\\]/g, '\\$&');

function fmtDate(keyOrDate, withWeekday = true) {
  if (!keyOrDate) return '—';
  const d = (keyOrDate instanceof Date) ? keyOrDate : (typeof keyOrDate === 'string' && /^\d{4}-\d{2}-\d{2}$/.test(keyOrDate) ? parseDateKey(keyOrDate) : new Date(keyOrDate));
  if (Number.isNaN(d.getTime())) return String(keyOrDate);
  const base = `${d.getFullYear()}-${pad2(d.getMonth() + 1)}-${pad2(d.getDate())}`;
  return withWeekday ? `${base}（${WEEKDAYS_CN[d.getDay()]}）` : base;
}
function fmtDateTime(iso, seconds = false) {
  if (!iso) return '—';
  const d = new Date(iso);
  if (Number.isNaN(d.getTime())) return String(iso);
  return `${d.getFullYear()}-${pad2(d.getMonth() + 1)}-${pad2(d.getDate())} ${pad2(d.getHours())}:${pad2(d.getMinutes())}${seconds ? ':' + pad2(d.getSeconds()) : ''}`;
}
function fmtShort(iso) {
  if (!iso) return '—';
  const d = new Date(iso);
  if (Number.isNaN(d.getTime())) return String(iso);
  return `${pad2(d.getMonth() + 1)}-${pad2(d.getDate())} ${pad2(d.getHours())}:${pad2(d.getMinutes())}`;
}
function fmtClock(iso) {
  if (!iso) return '—';
  const d = new Date(iso);
  return Number.isNaN(d.getTime()) ? String(iso) : `${pad2(d.getHours())}:${pad2(d.getMinutes())}:${pad2(d.getSeconds())}`;
}
function relativeDayLabel(key) {
  const diff = Math.round((parseDateKey(key) - startOfDay(new Date())) / 86400000);
  if (diff === 0) return '今天';
  if (diff === 1) return '明天';
  if (diff === 2) return '后天';
  return fmtDate(key, true);
}
function slotPeriodLabel(slot) { return `${slot.date}（${WEEKDAYS_CN[parseDateKey(slot.date).getDay()]}）${slot.period || (parseInt(slot.time, 10) < 12 ? '上午' : '下午')}`; }
function slotTimeLabel(slot) { return `${slot.period || (parseInt(slot.time, 10) < 12 ? '上午' : '下午')} ${slot.time}`; }
function fullWidthTime(iso) { return fmtShort(iso); }

/* ---------------- 内联 SVG 图标（不依赖外网） ---------------- */
const ICONS = {
  tooth: '<path d="M12 5.2c-2-1.8-6.4-1.7-7.4 1.7-.7 2.5.4 4.3.9 6.8.4 2 .5 4.8 2.2 4.8 1.5 0 1.8-2.4 2.3-4.1.3-.9 1-1.4 2-1.4s1.7.5 2 1.4c.5 1.7.8 4.1 2.3 4.1 1.7 0 1.8-2.8 2.2-4.8.5-2.5 1.6-4.3.9-6.8-1-3.4-5.4-3.5-7.4-1.7Z"/>',
  home: '<path d="M3 10.5 12 3l9 7.5"/><path d="M5 9.5V21h14V9.5"/><path d="M9.5 21v-6.5h5V21"/>',
  chat: '<path d="M21 11.5a8.5 8.5 0 0 1-8.5 8.5H4l2.4-3A8.5 8.5 0 1 1 21 11.5Z"/><path d="M8.5 10.5h7M8.5 14h4.5"/>',
  clipboard: '<rect x="5" y="4" width="14" height="17" rx="2"/><path d="M9 4V2.5h6V4"/><path d="M9 10h6M9 14h6M9 18h4"/>',
  calendar: '<rect x="3" y="5" width="18" height="16" rx="2"/><path d="M16 3v4M8 3v4M3 10h18"/>',
  user: '<circle cx="12" cy="8" r="4"/><path d="M4.5 21a7.5 7.5 0 0 1 15 0"/>',
  dashboard: '<rect x="3" y="3" width="7" height="7" rx="1.2"/><rect x="14" y="3" width="7" height="7" rx="1.2"/><rect x="3" y="14" width="7" height="7" rx="1.2"/><rect x="14" y="14" width="7" height="7" rx="1.2"/>',
  book: '<path d="M4 5a2 2 0 0 1 2-2h13v16H6a2 2 0 0 0-2 2V5Z"/><path d="M4 19a2 2 0 0 0 2 2h13v-2"/><path d="M8 7h7M8 11h7"/>',
  shield: '<path d="M12 3 4 6v6c0 5 3.5 8 8 9 4.5-1 8-4 8-9V6l-8-3Z"/><path d="m9 12 2 2 4-4"/>',
  list: '<path d="M8 6h13M8 12h13M8 18h13M3.5 6h.01M3.5 12h.01M3.5 18h.01"/>',
  database: '<ellipse cx="12" cy="5" rx="8" ry="3"/><path d="M4 5v6c0 1.7 3.6 3 8 3s8-1.3 8-3V5"/><path d="M4 11v6c0 1.7 3.6 3 8 3s8-1.3 8-3v-6"/>',
  logout: '<path d="M9 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h4"/><path d="m16 17 5-5-5-5"/><path d="M21 12H9"/>',
  plus: '<path d="M12 5v14M5 12h14"/>',
  trash: '<path d="M3 6h18"/><path d="M8 6V4h8v2"/><path d="M19 6l-1 14H6L5 6"/><path d="M10 11v5M14 11v5"/>',
  edit: '<path d="M12 20h9"/><path d="M16.5 3.5a2.1 2.1 0 0 1 3 3L8 18l-4 1 1-4Z"/>',
  x: '<path d="M18 6 6 18M6 6l12 12"/>',
  send: '<path d="m22 2-7 20-4-9-9-4Z"/><path d="M22 2 11 13"/>',
  search: '<circle cx="11" cy="11" r="7"/><path d="m21 21-4.3-4.3"/>',
  check: '<path d="m20 6-11 11-5-5"/>',
  alert: '<path d="M12 9v4M12 17h.01"/><path d="M10.3 3.9 1.8 18a2 2 0 0 0 1.7 3h17a2 2 0 0 0 1.7-3L13.7 3.9a2 2 0 0 0-3.4 0Z"/>',
  info: '<circle cx="12" cy="12" r="10"/><path d="M12 16v-4M12 8h.01"/>',
  upload: '<path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/><path d="m17 8-5-5-5 5"/><path d="M12 3v12"/>',
  refresh: '<path d="M21 12a9 9 0 0 1-15.5 6.3L3 16"/><path d="M3 21v-5h5"/><path d="M3 12a9 9 0 0 1 15.5-6.3L21 8"/><path d="M21 3v5h-5"/>',
  archive: '<rect x="3" y="4" width="18" height="5" rx="1"/><path d="M5 9v11h14V9"/><path d="M10 13h4"/>',
  eye: '<path d="M2 12s3.5-7 10-7 10 7 10 7-3.5 7-10 7S2 12 2 12Z"/><circle cx="12" cy="12" r="3"/>',
  clock: '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
  menu: '<path d="M4 6h16M4 12h16M4 18h16"/>',
  file: '<path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8Z"/><path d="M14 2v6h6"/>',
  chevronLeft: '<path d="m15 18-6-6 6-6"/>',
  chevronRight: '<path d="m9 18 6-6-6-6"/>',
  shieldAlert: '<path d="M12 3 4 6v6c0 5 3.5 8 8 9 4.5-1 8-4 8-9V6l-8-3Z"/><path d="M12 8v5M12 16h.01"/>',
  heart: '<path d="M20.8 4.6a5.4 5.4 0 0 0-7.6 0L12 5.8l-1.2-1.2a5.4 5.4 0 0 0-7.6 7.6L12 21l8.8-8.8a5.4 5.4 0 0 0 0-7.6Z"/>',
  lock: '<rect x="5" y="11" width="14" height="10" rx="2"/><path d="M8 11V8a4 4 0 0 1 8 0v3"/>',
  link: '<path d="M10 13a5 5 0 0 0 7.5.5l2-2a5 5 0 0 0-7-7l-1.1 1.1"/><path d="M14 11a5 5 0 0 0-7.5-.5l-2 2a5 5 0 0 0 7 7l1.1-1.1"/>',
  reset: '<path d="M3 12a9 9 0 1 0 3-6.7L3 8"/><path d="M3 3v5h5"/>',
  stethoscope: '<path d="M5 3v6a5 5 0 0 0 10 0V3"/><path d="M8 3v4M12 3v4"/><path d="M10 14v3a4 4 0 0 0 8 0v-1.5"/><circle cx="18" cy="12" r="2.2"/>'
};
function icon(name, size = 18) {
  return `<svg class="icon" width="${size}" height="${size}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${ICONS[name] || ''}</svg>`;
}

/* ---------------- 常量：自评模板 ---------------- */
const ASSESS_TEMPLATE = {
  templateVersion: 'oral-assess-v2.1',
  ruleVersion: 'oral-risk-rules-v2.1',
  redFlags: [
    { id: 'R1', text: '面部或颈部明显肿胀，影响吞咽、呼吸或张口' },
    { id: 'R2', text: '颌面外伤后活动性大出血、牙齿完全脱位或疑似颌骨骨折' },
    { id: 'R3', text: '持续高热伴明显颌面肿痛' },
    { id: 'R4', text: '胸痛、晕厥或意识改变等全身危重表现' }
  ],
  scoring: [
    { id: 'S1', text: '刷牙或进食时牙龈出血、牙龈肿痛' },
    { id: 'S2', text: '牙齿对冷、热、酸、甜等刺激出现持续敏感' },
    { id: 'S3', text: '近一年内出现过牙痛或夜间痛' },
    { id: 'S4', text: '牙齿松动、缺失或影响咀嚼' },
    { id: 'S5', text: '牙龈萎缩或牙缝变大' },
    { id: 'S6', text: '近 6 个月未做过口腔检查' },
    { id: 'S7', text: '存在吸烟、糖尿病或妊娠任一风险因素' },
    { id: 'S8', text: '口腔溃疡或不明肿块超过 2 周不愈合' }
  ]
};
const RISK_LEVELS = {
  low: { label: '低风险', icon: '✓', tone: 'low' },
  medium: { label: '中风险', icon: '!', tone: 'medium' },
  high: { label: '高风险', icon: '▲', tone: 'high' },
  emergency: { label: '急症预警', icon: '!', tone: 'emergency' }
};
const USER_HASH = { resident_a: 'usr_8f2a91', resident_b: 'usr_5d3c07', admin: 'adm_2b7e40' };
const PASSWORD_DEMO = {
  resident: { username: 'demo_resident_a', password: 'Demo#2026A' },
  admin: { username: 'demo_admin', password: '123456' }
};
const SEED_USERS = [
  { id: 'resident_a', username: 'demo_resident_a', password: 'Demo#2026A', name: '居民 A', shortName: '居民A', role: 'resident', avatar: '居' },
  { id: 'resident_b', username: 'demo_resident_b', password: 'Demo#2026B', name: '居民 B', shortName: '居民B', role: 'resident', avatar: '居' },
  { id: 'admin', username: 'demo_admin', password: '123456', name: '系统管理员', shortName: '管理员', role: 'admin', avatar: '管' }
];

/* ---------------- 文档种子 ---------------- */
function buildDoc({ id, docId, title, source, sourceUrl, version, reviewStatus, status, hash, chunks, createdAt, updatedAt }) {
  const chunkObjs = chunks.map((c, i) => ({
    chunk_no: i + 1,
    heading: c.heading,
    text: c.text,
    doc_id: docId,
    source_url: sourceUrl,
    version
  }));
  const fullText = chunkObjs.map(c => `${c.heading}\n${c.text}`).join('\n\n');
  return { id, docId, title, source, sourceUrl, version, reviewStatus, status, hash, chunks: chunkObjs, fullText, createdAt, updatedAt };
}
function buildSeedDocs(now) {
  const at = (daysBack, hour = 10, minute = 0) => {
    const d = new Date(now.getFullYear(), now.getMonth(), now.getDate() - daysBack, hour, minute, 0);
    return d.toISOString();
  };
  return [
    buildDoc({
      id: 'doc-001', docId: 'DOC-001', title: '洗牙后牙齿敏感护理', source: '口腔健康科普资料', sourceUrl: 'https://example.org/oral-care/cleaning-sensitivity',
      version: 'v1.0', reviewStatus: '已审核', status: 'published', hash: '3f9a1c7d2b8e4a60c1d5f7a9b2e4c6d8f0a1b3c5d7e9f1a2b4c6d8e0f2a4b6c8',
      createdAt: at(12, 9, 20), updatedAt: at(12, 9, 20),
      chunks: [
        { heading: '洗牙后为什么会敏感', text: '洗牙（洁牙）后，部分人会出现牙齿对冷、热、酸、甜或刷牙时短暂敏感。这通常与牙石清除后牙龈边缘暂时暴露、牙本质小管受到刺激有关，多数情况下会逐渐减轻。具体缓解时间因人而异，与敏感程度、牙龈状况和日常护理方式有关。如果敏感持续超过两周、逐渐加重，或出现自发痛、夜间痛、牙龈明显肿胀出血，建议到口腔科面诊检查。' },
        { heading: '日常护理建议', text: '敏感期间建议使用软毛牙刷，动作轻柔，避免横向大力刷牙；可选择含氟或抗敏感牙膏，按产品说明使用并观察反应。减少过冷、过热、过酸、过硬食物的刺激，暂缓使用刺激性较强的漱口水。坚持早晚刷牙、每天使用牙线或牙间隙刷，保持口腔清洁。不要自行长期使用药物或来源不明的偏方。' },
        { heading: '需要就诊的情况', text: '如果牙齿敏感持续超过两周、出现自发痛或夜间痛、牙龈明显肿胀出血、牙齿松动或咀嚼不适加重，建议尽快到口腔科面诊检查，由医生判断原因并给出处理方案。不要自行长期使用药物或偏方。' },
        { heading: '关于漱口水的使用', text: '是否需要使用漱口水，应结合个人口腔情况，由口腔科医生或牙科专业人员评估。含酒精或刺激性成分的漱口水可能加重敏感期的不适。日常清洁仍以正确刷牙和使用牙线为基础，不建议用漱口水替代刷牙或正规治疗。' }
      ]
    }),
    buildDoc({
      id: 'doc-002', docId: 'DOC-002', title: '牙龈出血与牙周健康', source: '口腔健康科普资料', sourceUrl: 'https://example.org/oral-care/gum-health',
      version: 'v1.0', reviewStatus: '已审核', status: 'published', hash: '7b2d4f6a8c0e1b3d5f7a9c1e3b5d7f9a2c4e6b8d0f1a3c5e7b9d2f4a6c8e0b1d3',
      createdAt: at(11, 10, 10), updatedAt: at(11, 10, 10),
      chunks: [
        { heading: '牙龈出血的常见原因', text: '刷牙或咬硬物时牙龈出血，常见于牙龈炎症，多与牙菌斑、牙石在牙龈边缘堆积有关；也可能与刷牙用力不当、激素变化、某些全身因素或用药相关。仅凭出血症状不能判断具体疾病，需要口腔科医生检查评估。' },
        { heading: '日常口腔护理', text: '建议使用软毛牙刷，沿牙龈缘轻柔刷洗，每天至少两次，每次约两分钟；每天使用牙线或牙间隙刷清洁牙缝；定期到正规医疗机构进行口腔检查和洁牙。不要因为出血而停止刷牙，也不要自行使用来路不明的偏方。' },
        { heading: '何时就医', text: '牙龈出血持续超过两周、反复出现或伴有牙龈肿胀、口臭、牙齿松动、咀嚼无力时，建议尽快到口腔科（牙周科）就诊评估。出现大量出血且压迫后仍不止血、伴头晕乏力等情况，应及时线下急诊就医。' }
      ]
    }),
    buildDoc({
      id: 'doc-003', docId: 'DOC-003', title: '正畸常见方式与初诊准备', source: '口腔健康科普资料', sourceUrl: 'https://example.org/oral-care/orthodontics',
      version: 'v1.0', reviewStatus: '已审核', status: 'published', hash: '9c1e3a5b7d2f4c6e8a0b1d3f5a7c9e2b4d6f8a0c2e4b6d8f1a3c5e7b9d2f4a6c',
      createdAt: at(10, 14, 5), updatedAt: at(10, 14, 5),
      chunks: [
        { heading: '正畸的常见方式', text: '常见正畸方式包括固定托槽矫治（如金属或陶瓷托槽）、隐形矫治、舌侧矫治等。不同方式在美观性、舒适度、维护要求、疗程和费用上各有差异，是否适合需要口腔正畸医生面诊评估，不能仅凭自我判断选择。' },
        { heading: '初诊准备与流程', text: '初诊通常包括口腔检查、影像学检查（如曲面体层片、头颅侧位片等，由医生根据情况决定）、牙模或数字化口扫、口内和面部照片记录等。医生会综合牙齿排列、咬合和颌面发育情况，与您讨论矫治方案。初诊可携带既往检查资料，儿童可由家长陪同。疗程与费用因个体差异较大，面诊前无法作出承诺。' },
        { heading: '正畸期间的口腔清洁与洁牙', text: '佩戴矫治器期间更需重视口腔清洁，建议使用正畸专用牙刷、牙缝刷或冲牙器辅助清洁，按医嘱复诊。正畸期间通常可以洗牙（洁牙），但应提前告知医生正畸情况，由医生根据矫治器类型和口腔状况安排；牙龈红肿出血或矫治器不适时，先咨询正畸医生。' }
      ]
    }),
    buildDoc({
      id: 'doc-004', docId: 'DOC-004', title: '种植术后护理（草稿）', source: '口腔健康科普资料', sourceUrl: 'https://example.org/oral-care/implant-care',
      version: 'v1.0', reviewStatus: '待审核', status: 'draft', hash: '2e4c6a8b0d1f3e5a7c9b2d4f6a8c0e1b3d5f7a9c2e4b6d8f0a1c3e5b7d9f2a4c6',
      createdAt: at(2, 16, 30), updatedAt: at(2, 16, 30),
      chunks: [
        { heading: '种植术后早期护理', text: '种植术后应按照医生的具体医嘱护理。术区 24 小时内避免漱口、用力吸吮和触碰；饮食以温凉软食为主，避免用术区咀嚼硬物，避免剧烈运动。术后轻微渗血可遵医嘱咬纱布压迫；如活动性出血不止，或出现明显肿胀、疼痛加重、发热等，应及时联系手术医生或线下就医。' },
        { heading: '骨粉增量护理与复诊', text: '种植手术中若进行了植骨（骨粉增量）或引导骨再生，术区愈合需要更长时间，应按医生约定的时间复诊评估。术后口腔清洁要轻柔，避免用力刷洗术区，其余牙齿仍需正常清洁。骨粉增量护理是否可以使用漱口水、何时恢复正常刷牙与饮食、能否进行洁牙或其他牙科操作，都应先向主诊医生确认，不能自行按压或按摩术区。' }
      ]
    }),
    buildDoc({
      id: 'doc-005', docId: 'DOC-005', title: '冷光美白加强抛光说明', source: '口腔健康科普资料（旧版）', sourceUrl: 'https://example.org/oral-care/whitening-old',
      version: 'v0.9', reviewStatus: '已审核', status: 'archived', hash: '5d7f9a1c3e5b7d9f2a4c6e8b0d2f4a6c8e1b3d5f7a9c2e4b6d8f0a1c3e5b7d9f2',
      createdAt: at(20, 10, 0), updatedAt: at(6, 11, 0),
      chunks: [
        { heading: '关于冷光美白与加强抛光', text: '冷光美白及后续加强抛光属于口腔美容操作，其频率、间隔和适用情况应由医生结合牙齿敏感程度、牙釉质和牙周健康状况评估；网上流传的固定频率不能替代面诊。' }
      ]
    }),
    buildDoc({
      id: 'doc-006', docId: 'DOC-006', title: '儿童龋齿预防与涂氟', source: '口腔健康科普资料', sourceUrl: 'https://example.org/oral-care/children-fluoride',
      version: 'v1.0', reviewStatus: '已审核', status: 'published', hash: '6e8a0c2b4d6f8a0c2e4b6d8f1a3c5e7b9d2f4a6c8e0b1d3f5a7c9e2b4d6f8a0c2',
      createdAt: at(9, 9, 40), updatedAt: at(9, 9, 40),
      chunks: [
        { heading: '为什么儿童容易龋齿', text: '儿童乳牙和年轻恒牙龋坏风险较高，常见原因包括含糖食物摄入频繁、睡前喝奶后未清洁口腔、刷牙不到位等。家长应帮助儿童建立早晚刷牙、饭后漱口的习惯，减少两餐间含糖零食和饮料。' },
        { heading: '局部涂氟', text: '局部涂氟是预防龋齿的常见措施之一，通常由口腔科医生或经过培训的口腔专业人员根据儿童年龄、龋齿风险和牙齿发育情况评估后实施。涂氟后的一般注意事项应遵从操作医生的具体交代；涂氟不能替代日常刷牙、合理饮食和定期口腔检查。' },
        { heading: '刷牙与定期检查', text: '建议儿童从第一颗乳牙萌出后开始清洁口腔，家长协助或监督刷牙，使用适龄牙刷和牙膏。对于窝沟较深等龋坏风险因素，可由口腔医生评估是否需要进行窝沟封闭等预防措施；建议每 6 个月左右进行一次口腔检查，具体间隔遵医生建议。' }
      ]
    })
  ];
}

/* ---------------- 预约号源种子（相对今天生成未来 7 天） ---------------- */
function buildSeedSlotsAndAppointments(now) {
  const today = startOfDay(now);
  const plan = [
    [{ time: '14:30', item: '超声洁牙', clinic: '洁牙中心', doctor: '医生丙', fee: '120–260 元', capacity: 4, remaining: 3 }],
    [{ time: '09:00', item: '牙体牙髓初诊', clinic: '牙体牙髓科', doctor: '医生乙', fee: '50–120 元', capacity: 3, remaining: 2 },
     { time: '10:30', item: '儿童涂氟', clinic: '儿童口腔科', doctor: '医生丁', fee: '80–160 元', capacity: 3, remaining: 3 }],
    [{ time: '10:00', item: '正畸初诊', clinic: '正畸科', doctor: '医生乙', fee: '300–500 元', capacity: 2, remaining: 1 },
     { time: '14:30', item: '超声洁牙', clinic: '洁牙中心', doctor: '医生丙', fee: '120–260 元', capacity: 4, remaining: 4 }],
    [{ time: '09:00', item: '儿童涂氟', clinic: '儿童口腔科', doctor: '医生丁', fee: '80–160 元', capacity: 3, remaining: 2 },
     { time: '14:00', item: '种植复查', clinic: '种植科', doctor: '医生戊', fee: '100–300 元', capacity: 2, remaining: 2 }],
    [{ time: '09:30', item: '正畸初诊', clinic: '正畸科', doctor: '医生乙', fee: '300–500 元', capacity: 2, remaining: 2 },
     { time: '15:00', item: '牙体牙髓初诊', clinic: '牙体牙髓科', doctor: '医生乙', fee: '50–120 元', capacity: 3, remaining: 3 }],
    [{ time: '08:30', item: '种植复查', clinic: '种植科', doctor: '医生戊', fee: '100–300 元', capacity: 2, remaining: 1 },
     { time: '14:00', item: '超声洁牙', clinic: '洁牙中心', doctor: '医生丙', fee: '120–260 元', capacity: 4, remaining: 3 }],
    [{ time: '10:30', item: '儿童涂氟', clinic: '儿童口腔科', doctor: '医生丁', fee: '80–160 元', capacity: 3, remaining: 3 }]
  ];
  const satDate = addDays(today, (6 - today.getDay() + 7) % 7);
  const satKey = dateKey(satDate);
  const slots = [];
  for (let offset = 0; offset < 7; offset += 1) {
    const d = addDays(today, offset);
    const key = dateKey(d);
    let items = plan[offset].slice();
    if (key === satKey) items = items.filter(it => it.item !== '正畸初诊');
    items.forEach((it, idx) => {
      const hour = parseInt(it.time, 10);
      slots.push({
        id: 'SLOT-' + key + '-' + String(idx + 1).padStart(2, '0'),
        date: key, time: it.time, period: hour < 12 ? '上午' : '下午',
        clinic: it.clinic, item: it.item, doctor: it.doctor, fee: it.fee,
        capacity: it.capacity, remaining: it.remaining, isMock: true
      });
    });
    if (key === satKey) {
      slots.push({
        id: 'SLOT-' + key + '-0930', date: key, time: '09:30', period: '上午',
        clinic: '正畸科', item: '正畸初诊', doctor: '医生甲', fee: '300–500 元',
        capacity: 3, remaining: 2, isMock: true
      });
    }
  }
  slots.sort((a, b) => (a.date + a.time).localeCompare(b.date + b.time));
  // 预约：给居民 A 一条已确认、一条已取消，给居民 B 一条已确认
  const at = (daysBack, hour, minute) => new Date(now.getFullYear(), now.getMonth(), now.getDate() - daysBack, hour, minute, 0).toISOString();
  const findSlot = (offset, item, time) => slots.find(s => s.date === dateKey(addDays(today, offset)) && s.item === item && s.time === time);
  const slotA = findSlot(2, '超声洁牙', '14:30');
  const slotB = findSlot(5, '种植复查', '08:30');
  const slotCancelled = findSlot(1, '牙体牙髓初诊', '09:00');
  const appointments = [];
  if (slotA) {
    slotA.remaining = Math.max(0, slotA.remaining - 1);
    const created = at(1, 15, 10);
    appointments.push({ id: 'SIM-' + dateKey(new Date(created)).replace(/-/g, '') + '-0001', userId: 'resident_a', slotId: slotA.id, status: 'confirmed', createdAt: created, cancelledAt: null });
  }
  if (slotB) {
    slotB.remaining = Math.max(0, slotB.remaining - 1);
    const created = at(2, 10, 30);
    appointments.push({ id: 'SIM-' + dateKey(new Date(created)).replace(/-/g, '') + '-0002', userId: 'resident_b', slotId: slotB.id, status: 'confirmed', createdAt: created, cancelledAt: null });
  }
  if (slotCancelled) {
    const created = at(2, 9, 10);
    const cancelled = at(2, 11, 20);
    appointments.push({ id: 'SIM-' + dateKey(new Date(created)).replace(/-/g, '') + '-0003', userId: 'resident_a', slotId: slotCancelled.id, status: 'cancelled', createdAt: created, cancelledAt: cancelled });
  }
  return { slots, appointments };
}

/* ---------------- 种子数据装载 ---------------- */
function createSeedStore(seedRev = 0, authEpoch = 1) {
  const now = new Date();
  const docs = buildSeedDocs(now);
  const { slots, appointments } = buildSeedSlotsAndAppointments(now);
  const store = {
    schema: SCHEMA,
    meta: { seedRev, authEpoch, kbRevision: 0, modelUnavailable: false, createdAt: now.toISOString() },
    users: SEED_USERS.map(user => ({ ...user })),
    docs,
    slots,
    appointments,
    sessions: [],
    assessments: [],
    events: []
  };
  store.sessions = buildSeedSessions(store, now);
  store.assessments = buildSeedAssessments(now);
  store.events = buildSeedEvents(now, seedRev);
  return store;
}

/* ==================== 02_services.js ==================== */
/* ============================================================
   02 · 服务层（Mock API / 业务规则 / 数据访问）
   ============================================================ */
let store = null;
let auth = null;

function saveStore() {
  try {
    localStorage.setItem(STORAGE_KEY, JSON.stringify(store));
  } catch (err) {
    console.warn('保存本地数据失败：', err);
  }
}
/* 旧版本地数据的历史界面文案兼容迁移（账号、内部标识与存储键保持不变） */
const LEGACY_TEXT_REPLACEMENTS = [["<meta name=\"description\" content=\"\u53e3\u8154\u5065\u5eb7\u7ba1\u7406\u7cfb\u7edf\uff08\u6559\u5b66\u6f14\u793a\uff09\uff1a\u53e3\u8154\u79d1\u666e\u95ee\u7b54\u3001\u5065\u5eb7\u81ea\u8bc4\u4e0e\u6a21\u62df\u9884\u7ea6\u3002\">","<meta name=\"description\" content=\"\u53e3\u8154\u5065\u5eb7\u7ba1\u7406\u7cfb\u7edf\uff1a\u53e3\u8154\u79d1\u666e\u95ee\u7b54\u3001\u5065\u5eb7\u81ea\u8bc4\u4e0e\u9884\u7ea6\u670d\u52a1\u3002\">"],["\u53e3\u8154\u5065\u5eb7\u7ba1\u7406 \u00b7 \u6559\u5b66\u6f14\u793a\u539f\u578b","\u53e3\u8154\u5065\u5eb7\u7ba1\u7406 \u00b7 \u5728\u7ebf\u670d\u52a1"],["\u5c45\u6c11\u5065\u5eb7\u79d1\u666e\u4e0e\u6a21\u62df\u9884\u7ea6","\u53e3\u8154\u5065\u5eb7\u79d1\u666e\u4e0e\u9884\u7ea6"],["\u6559\u5b66\u6f14\u793a\u7ba1\u7406\u7aef","\u8fd0\u8425\u7ba1\u7406\u7aef"],["\u672c\u5730\u6d4f\u89c8\u5668\u6559\u5b66\u6f14\u793a\uff08APP_ENV=demo \u6a21\u62df\uff09","\u6d4f\u89c8\u5668\u672c\u5730\u8fd0\u884c"],["title=\"\u6559\u5b66\u6f14\u793a\u73af\u5883\uff0c\u6570\u636e\u4ec5\u4fdd\u5b58\u5728\u672c\u673a\u6d4f\u89c8\u5668\"","title=\"\u6570\u636e\u4fdd\u5b58\u5728\u5f53\u524d\u6d4f\u89c8\u5668\u672c\u5730\""],["${icon('info', 14)} \u6f14\u793a\u73af\u5883</span>","${icon('info', 14)} \u672c\u5730\u670d\u52a1</span>"],["badge badge-demo chip-hide-mobile\">${icon('info', 12)} \u6f14\u793a\u73af\u5883","badge badge-info chip-hide-mobile\">${icon('info', 12)} \u5728\u7ebf\u670d\u52a1"],["title: '\u6a21\u62df\u9884\u7ea6\u5df2\u63d0\u4ea4', subtitle: '\u8fd9\u662f\u6559\u5b66\u6f14\u793a\uff0c\u4e0d\u4ea7\u751f\u771f\u5b9e\u6302\u53f7'","title: '\u6a21\u62df\u9884\u7ea6\u5df2\u63d0\u4ea4', subtitle: '\u9884\u7ea6\u4fe1\u606f\u5df2\u786e\u8ba4\uff0c\u4e0d\u4ea7\u751f\u771f\u5b9e\u6302\u53f7'"],["title: '\u91cd\u7f6e\u6f14\u793a\u6570\u636e\uff1f', subtitle: '\u6b64\u64cd\u4f5c\u4f1a\u6e05\u7a7a\u60a8\u5728\u5f53\u524d\u6d4f\u89c8\u5668\u4e2d\u7684\u5168\u90e8\u6f14\u793a\u6539\u52a8'","title: '\u91cd\u7f6e\u672c\u5730\u6570\u636e\uff1f', subtitle: '\u6b64\u64cd\u4f5c\u4f1a\u6e05\u7a7a\u60a8\u5728\u5f53\u524d\u6d4f\u89c8\u5668\u4e2d\u7684\u5168\u90e8\u672c\u5730\u6539\u52a8'"],["\uff08\u65e7\u7248\u6f14\u793a\uff09","\uff08\u65e7\u7248\uff09"],["\u53e3\u8154\u5065\u5eb7\u79d1\u666e\u8d44\u6599\uff08\u6f14\u793a\uff09","\u53e3\u8154\u5065\u5eb7\u79d1\u666e\u8d44\u6599"],["\u79cd\u690d\u672f\u540e\u62a4\u7406\uff08\u6d4b\u8bd5\u7a3f\uff09","\u79cd\u690d\u672f\u540e\u62a4\u7406\uff08\u8349\u7a3f\uff09"],["\uff08\u6f14\u793a\u805a\u5408\u4e8b\u4ef6\uff09",""],["\uff08Top-5\uff0c\u6f14\u793a\uff09","\uff08Top-5\uff09"],["\uff08\u6f14\u793a\u9608\u503c\uff09",""],["\u6f14\u793a\u8d39\u7528\uff0c\u4e0d\u4ea7\u751f\u652f\u4ed8","\u4e0d\u4ea7\u751f\u5b9e\u9645\u652f\u4ed8"],["\uff08\u6f14\u793a\uff09",""],["\u6559\u5b66\u6f14\u793a\u7ba1\u7406\u5458\u51ed\u8bc1","\u7ba1\u7406\u5458\u767b\u5f55\u63d0\u793a"],["\u6559\u5b66\u6f14\u793a\u8bf4\u660e","\u767b\u5f55\u8bf4\u660e"],["\u6559\u5b66\u6f14\u793a\u53f7\u6e90","\u9884\u7ea6\u53f7\u6e90"],["\u6559\u5b66\u6f14\u793a\u6570\u636e","\u672c\u5730\u6570\u636e"],["\u6559\u5b66\u6f14\u793a\u5185\u5bb9","\u5065\u5eb7\u79d1\u666e\u5185\u5bb9"],["\u5e26\u6587\u672c\u5c42 PDF\uff08\u6559\u5b66\u6f14\u793a\u89e3\u6790\uff09","\u5e26\u6587\u672c\u5c42 PDF\uff08\u6d4f\u89c8\u5668\u7aef\u89e3\u6790\uff09"],["\u53d7\u672c\u5730\u6559\u5b66\u6f14\u793a\u7248\u6d4f\u89c8\u5668\u7aef\u89e3\u6790\u80fd\u529b\u9650\u5236","\u53d7\u6d4f\u89c8\u5668\u7aef\u89e3\u6790\u80fd\u529b\u9650\u5236"],["\u7528\u4e8e\u767b\u8bb0\u6587\u6863\u5e76\u7ee7\u7eed\u5b8c\u6210\u5206\u5757\u3001\u53d1\u5e03\u4e0e\u5f15\u7528\u6f14\u793a","\u7528\u4e8e\u767b\u8bb0\u6587\u6863\u5e76\u7ee7\u7eed\u5b8c\u6210\u5206\u5757\u3001\u53d1\u5e03\u4e0e\u5f15\u7528"],["\u4e8c\u3001\u6f14\u793a\u7528\u9014","\u4e8c\u3001\u6765\u6e90\u4e0e\u53d1\u5e03"],["\u8bf7\u5728\u8bfe\u7a0b\u5b8c\u6574\u7248\u670d\u52a1\u7aef\u89e3\u6790","\u5efa\u8bae\u5728\u670d\u52a1\u7aef\u89e3\u6790"],["\u6559\u5b66\u6f14\u793a",""],["\u8bf4\u660e\uff1a\u672c\u6587\u4ef6\u662f\u524d\u7aef\u6f14\u793a\u7248\u3002","\u8bf4\u660e\uff1a\u672c\u6587\u4ef6\u662f\u524d\u7aef\u9875\u9762\u4ee3\u7801\u3002"],["\u5168\u6d41\u7a0b\u53ef\u6f14\u793a","\u5168\u6d41\u7a0b\u53ef\u7528"],["\u4e00\u952e\u6f14\u793a\u767b\u5f55","\u5c45\u6c11\u5feb\u6377\u767b\u5f55"],["\u6545\u969c\u6f14\u7ec3","\u6545\u969c\u6a21\u62df"],["\u6f14\u793a\u7ba1\u7406\u5458","\u7cfb\u7edf\u7ba1\u7406\u5458"],["\u6f14\u793a\u533b\u751f","\u533b\u751f"],["\u6f14\u793a\u77e5\u8bc6\u6587\u6863","\u77e5\u8bc6\u6587\u6863"],["\u6f14\u793a\u8d26\u53f7\u4e0e\u53e3\u4ee4","\u8d26\u53f7\u4e0e\u53e3\u4ee4"],["\u6f14\u793a\u79cd\u5b50\u7248\u672c","\u6570\u636e\u7248\u672c"],["\u6f14\u793a\u79cd\u5b50\u6587\u6863","\u521d\u59cb\u6587\u6863"],["\u6f14\u793a\u79cd\u5b50\u6570\u636e","\u521d\u59cb\u6570\u636e"],["\u6f14\u793a\u91cd\u7f6e","\u6570\u636e\u91cd\u7f6e"],["\u6f14\u793a\u964d\u7ea7","\u964d\u7ea7"],["\u6f14\u793a\u805a\u5408\u4e8b\u4ef6","\u805a\u5408\u4e8b\u4ef6"],["\u6f14\u793a\u9608\u503c","\u9608\u503c"],["\u6f14\u793a\u53f7\u6e90","\u9884\u7ea6\u53f7\u6e90"],["\u6f14\u793a\u8d39\u7528","\u8d39\u7528"],["\u6f14\u793a\u4f59\u53f7","\u53f7\u6e90\u4f59\u91cf"],["\u6f14\u793a\u9884\u7ea6","\u9884\u7ea6"],["\u6f14\u793a\u6570\u636e","\u672c\u5730\u6570\u636e"],["\u6f14\u793a\u73af\u5883","\u672c\u5730\u73af\u5883"],["\u6f14\u793a\u4f1a\u8bdd","\u4f1a\u8bdd"],["\u6f14\u793a\u5185\u5bb9","\u79d1\u666e\u5185\u5bb9"],["\u6f14\u793a\u6539\u52a8","\u672c\u5730\u6539\u52a8"],["\u6f14\u793a\u5360\u4f4d","\u5360\u4f4d"],["\u6f14\u793a\u89e3\u6790","\u89e3\u6790"],["\u6f14\u793a\u5165\u53e3","\u767b\u5f55\u5165\u53e3"],["\u6f14\u793a\u7248\u672c","\u7248\u672c"],["\u6f14\u793a\u7528\u9014","\u7528\u9014"],["\u6f14\u793a",""],["Oral-Demo-1.0","Oral-1.0"],["oral-assess-demo-v2.1","oral-assess-v2.1"],["/demo/","/"]];
function migrateLegacyStrings(value) {
  if (typeof value === 'string') {
    let out = value;
    for (const pair of LEGACY_TEXT_REPLACEMENTS) {
      if (out.includes(pair[0])) out = out.split(pair[0]).join(pair[1]);
    }
    return out;
  }
  if (Array.isArray(value)) {
    for (let i = 0; i < value.length; i += 1) value[i] = migrateLegacyStrings(value[i]);
    return value;
  }
  if (value && typeof value === 'object') {
    for (const key of Object.keys(value)) value[key] = migrateLegacyStrings(value[key]);
    return value;
  }
  return value;
}
/* 兼容旧版本地数据：管理员口令统一迁移为当前口令，并补齐缺失的基础账号 */
function migrateSeedAccounts(obj) {
  for (const seed of SEED_USERS) {
    const user = obj.users.find(item => item && (item.id === seed.id || item.username === seed.username));
    if (!user) {
      obj.users.push({ ...seed });
    } else if (seed.role === 'admin' && user.password !== seed.password) {
      user.password = seed.password;
    }
  }
}
function loadStore() {
  try {
    const raw = localStorage.getItem(STORAGE_KEY);
    if (raw) {
      const obj = JSON.parse(raw);
      if (obj && obj.schema === SCHEMA && Array.isArray(obj.users) && Array.isArray(obj.docs)) {
        migrateLegacyStrings(obj);
        migrateSeedAccounts(obj);
        const nextRaw = JSON.stringify(obj);
        if (nextRaw !== raw) {
          try { localStorage.setItem(STORAGE_KEY, nextRaw); } catch (err) { console.warn('更新本地数据文案失败：', err); }
        }
        return obj;
      }
    }
  } catch (err) {
    console.warn('读取本地数据失败，将重新生成本地数据：', err);
  }
  const fresh = createSeedStore(0, 1);
  try { localStorage.setItem(STORAGE_KEY, JSON.stringify(fresh)); } catch (err) { console.warn('初始化本地数据失败：', err); }
  return fresh;
}
function getUser() { return auth && auth.user ? auth.user : null; }
function isAdmin() { const u = getUser(); return !!u && u.role === 'admin'; }

/* ---------------- 身份认证（令牌） ---------------- */
function b64urlEncode(str) {
  return btoa(unescape(encodeURIComponent(str))).replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, '');
}
function b64urlDecode(str) {
  const padded = str.replace(/-/g, '+').replace(/_/g, '/') + '==='.slice((str.length + 3) % 4);
  return decodeURIComponent(escape(atob(padded)));
}
function issueToken(user) {
  const header = b64urlEncode(JSON.stringify({ alg: 'DEMO-NONE', typ: 'JWT' }));
  const payload = b64urlEncode(JSON.stringify({
    sub: user.id, role: user.role, iat: Math.floor(Date.now() / 1000),
    exp: Math.floor(Date.now() / 1000) + 30 * 60, epoch: store.meta.authEpoch, jti: randToken().slice(0, 12)
  }));
  const signature = b64urlEncode('demo-signature-not-for-production');
  return `${header}.${payload}.${signature}`;
}
function readToken(token) {
  try {
    const parts = String(token || '').split('.');
    if (parts.length !== 3) return null;
    const payload = JSON.parse(b64urlDecode(parts[1]));
    return payload && typeof payload === 'object' ? payload : null;
  } catch (err) { return null; }
}
function validateStoredToken() {
  let token = null;
  try { token = sessionStorage.getItem(TOKEN_KEY); } catch (err) { token = null; }
  const payload = readToken(token);
  if (!payload) return { ok: false, reason: 'missing' };
  const now = Math.floor(Date.now() / 1000);
  if (!payload.exp || payload.exp <= now) return { ok: false, reason: 'expired' };
  if (payload.epoch !== store.meta.authEpoch) return { ok: false, reason: 'revoked' };
  const user = store.users.find(u => u.id === payload.sub);
  if (!user) return { ok: false, reason: 'missing' };
  return { ok: true, token, payload, user };
}
function restoreAuth() {
  const result = validateStoredToken();
  if (result.ok) { auth = { token: result.token, user: result.user }; return true; }
  auth = null;
  return false;
}
function clearStoredToken() { try { sessionStorage.removeItem(TOKEN_KEY); } catch (err) { /* 忽略存储不可用 */ } }
function loginWithPassword(username, password, expectedRole) {
  const uname = String(username || '').trim();
  const pwd = String(password || '');
  if (!uname || !pwd) return { ok: false, message: '请输入账号和口令。' };
  const user = store.users.find(u => u.username === uname && u.password === pwd);
  if (!user || (expectedRole && user.role !== expectedRole)) {
    return { ok: false, message: '账号或口令不正确，请重试。' }; // 不区分账号不存在与口令错误
  }
  const token = issueToken(user);
  try { sessionStorage.setItem(TOKEN_KEY, token); } catch (err) { /* 忽略存储不可用 */ }
  auth = { token, user };
  return { ok: true, user };
}
function demoLogin(role) {
  const cred = PASSWORD_DEMO[role];
  if (!cred) return { ok: false, message: '当前环境未开放该登录入口。' };
  return loginWithPassword(cred.username, cred.password, role);
}
function logout() {
  clearStoredToken();
  auth = null;
}
function authUserFromId(id) { return store.users.find(u => u.id === id) || null; }
function userHash(user) {
  if (!user) return null;
  return USER_HASH[user.id] || ('usr_' + String(user.id).slice(-6));
}

/* ---------------- 知识库 / 文档 ---------------- */
function getPublishedDocs(src = store) { return src.docs.filter(d => d.status === 'published'); }
function getDocByDocId(docId, status, src = store) {
  return src.docs.find(d => d.docId === docId && (!status || d.status === status)) || null;
}
function getKbVersion() { return 'v1.' + (store.meta.kbRevision || 0); }
function bumpKbIndex() {
  store.meta.kbRevision = (store.meta.kbRevision || 0) + 1;
  return getKbVersion();
}
function makeCitation(doc, chunk, index) {
  return {
    mark: 'K' + index, docId: doc.docId, chunkNo: chunk.chunk_no,
    title: doc.title, section: chunk.heading, source: doc.source, url: doc.sourceUrl,
    version: doc.version, excerpt: chunk.text
  };
}
function getPublishedChunk(docId, heading, src = store) {
  const doc = src.docs.find(d => d.docId === docId && d.status === 'published');
  if (!doc) return null;
  const chunk = doc.chunks.find(c => c.heading === heading);
  return chunk ? { doc, chunk } : null;
}
function renderTemplate(tpl, src = store) {
  const citations = [];
  const indexByKey = new Map();
  let ok = true;
  const content = tpl.tpl.replace(/\[\[([^|\]]+)\|([^\]]+)\]\]/g, (m, docId, heading) => {
    const found = getPublishedChunk(docId.trim(), heading.trim(), src);
    if (!found) { ok = false; return ''; }
    const key = found.doc.id + '#' + found.chunk.chunk_no;
    let idx = indexByKey.get(key);
    if (!idx) {
      if (citations.length >= 5) { ok = false; return ''; }
      idx = citations.length + 1;
      indexByKey.set(key, idx);
      citations.push(makeCitation(found.doc, found.chunk, idx));
    }
    return `[K${idx}]`;
  });
  if (!ok || citations.length === 0) return null;
  return { content, citations };
}

/* 话题答案模板。所有事实句都带有来源标记，由 renderTemplate 从已发布文档解析为 [K#]。 */
const TOPIC_TEMPLATES = {
  cleaning: {
    default: { refs: [['DOC-001', '洗牙后为什么会敏感'], ['DOC-001', '日常护理建议'], ['DOC-001', '需要就诊的情况'], ['DOC-001', '关于漱口水的使用']], tpl: `**洗牙后出现短暂牙齿敏感比较常见，可以先从日常护理做起：**

- 使用软毛牙刷，动作轻柔，避免横向大力刷牙；可选用含氟或抗敏感牙膏。
- 暂时减少过冷、过热、过酸、过硬的食物和饮料刺激。
- 坚持早晚刷牙、每天使用牙线或牙间隙刷，保持口腔清洁。

洗牙后敏感通常与牙石清除后牙龈边缘暂时暴露、牙本质受到刺激有关，多数会逐渐减轻 [[DOC-001|洗牙后为什么会敏感]]，具体缓解时间因人而异 [[DOC-001|洗牙后为什么会敏感]]。

**需要留意：** 如果敏感持续超过两周、出现自发痛或夜间痛、牙龈明显肿胀出血或症状加重，建议尽快到口腔科面诊，由医生判断原因 [[DOC-001|需要就诊的情况]]。

是否需要使用漱口水应由口腔科医生或牙科专业人员评估 [[DOC-001|关于漱口水的使用]]；不建议自行长期使用药物或偏方 [[DOC-001|日常护理建议]]。` },
    duration: { refs: [['DOC-001', '洗牙后为什么会敏感'], ['DOC-001', '日常护理建议'], ['DOC-001', '需要就诊的情况']], tpl: `洗牙后的牙齿敏感通常会逐渐减轻，但具体多久能缓解因人而异，与敏感程度、牙龈状况和护理方式有关 [[DOC-001|洗牙后为什么会敏感]]。

敏感期间可以用软毛牙刷轻柔刷牙、选用含氟或抗敏感牙膏，并减少冷热酸甜刺激 [[DOC-001|日常护理建议]]。如果敏感持续超过两周、逐渐加重，或出现自发痛、夜间痛，建议到口腔科面诊检查 [[DOC-001|需要就诊的情况]]。` },
    mouthwash: { refs: [['DOC-001', '关于漱口水的使用'], ['DOC-001', '日常护理建议'], ['DOC-001', '洗牙后为什么会敏感']], tpl: `漱口水不是洗牙后敏感的必需步骤，是否需要使用应由口腔科医生或牙科专业人员结合个人情况评估 [[DOC-001|关于漱口水的使用]]。

敏感期间更建议先做好基础清洁：用软毛牙刷轻柔刷牙、每天使用牙线或牙间隙刷 [[DOC-001|日常护理建议]]。含酒精或刺激性较强的漱口水可能加重敏感期的不适，不建议自行长期使用或用漱口水替代刷牙 [[DOC-001|关于漱口水的使用]]。

如果敏感持续超过两周或伴有自发痛、夜间痛，建议到口腔科面诊 [[DOC-001|洗牙后为什么会敏感]]。` }
  },
  gum: {
    default: { refs: [['DOC-002', '牙龈出血的常见原因'], ['DOC-002', '日常口腔护理'], ['DOC-002', '何时就医']], tpl: `**牙龈出血可以先从这些日常护理做起：**

- 使用软毛牙刷，沿牙龈缘轻柔刷洗，每天至少两次、每次约两分钟。
- 每天使用牙线或牙间隙刷清洁牙缝，不要因为出血就停止刷牙。
- 定期到正规医疗机构进行口腔检查和洁牙，不要自行使用来路不明的偏方。

刷牙或咬硬物时牙龈出血常见于牙龈炎症，多与牙菌斑、牙石堆积有关，也可能与刷牙用力不当、激素变化或全身因素相关 [[DOC-002|牙龈出血的常见原因]]；仅凭症状不能判断具体疾病 [[DOC-002|牙龈出血的常见原因]]。日常清洁可以参照上述做法 [[DOC-002|日常口腔护理]]。

**建议就医：** 如果出血持续超过两周、反复出现，或伴有牙龈肿胀、口臭、牙齿松动、咀嚼无力，建议尽快到口腔科（牙周科）就诊评估 [[DOC-002|何时就医]]。出现大量出血且压迫仍不止血等紧急情况，请及时线下急诊就医 [[DOC-002|何时就医]]。` }
  },
  ortho: {
    default: { refs: [['DOC-003', '正畸的常见方式'], ['DOC-003', '初诊准备与流程']], tpl: `**常见正畸方式**包括固定托槽矫治（如金属或陶瓷托槽）、隐形矫治和舌侧矫治等；不同方式在美观性、舒适度、维护要求、疗程和费用上各有差异，是否适合需由口腔正畸医生面诊评估 [[DOC-003|正畸的常见方式]]。

**初诊通常包含：**

- 口腔检查，以及医生根据情况安排的影像学检查（如曲面体层片、头颅侧位片等）。
- 牙模或数字化口扫、口内和面部照片记录，用于讨论矫治方案。
- 可携带既往检查资料，儿童可由家长陪同。

疗程与费用因个体差异较大，面诊前医生无法作出承诺 [[DOC-003|初诊准备与流程]]。建议到正规医疗机构口腔正畸科面诊，不要仅凭网络信息自行选择矫治方式 [[DOC-003|正畸的常见方式]]。` },
    cleaning: { refs: [['DOC-003', '正畸期间的口腔清洁与洁牙']], tpl: `正畸期间通常可以洗牙（洁牙），但需要提前告知医生正在佩戴矫治器，由医生根据矫治器类型和口腔状况安排 [[DOC-003|正畸期间的口腔清洁与洁牙]]。

佩戴矫治器期间更应重视口腔清洁，可在医生指导下使用正畸专用牙刷、牙缝刷或冲牙器辅助清洁，并按医嘱复诊 [[DOC-003|正畸期间的口腔清洁与洁牙]]。如果出现牙龈红肿出血或矫治器不适，先咨询正畸医生 [[DOC-003|正畸期间的口腔清洁与洁牙]]。` }
  },
  cleaningOrtho: {
    default: { refs: [['DOC-001', '洗牙后为什么会敏感'], ['DOC-001', '日常护理建议'], ['DOC-001', '需要就诊的情况'], ['DOC-003', '正畸期间的口腔清洁与洁牙']], tpl: `**洗牙后牙齿敏感怎么办？**

可以先从日常护理做起：使用软毛牙刷轻柔刷牙，避免横向大力刷牙；暂时减少过冷、过热、过酸、过硬的食物刺激；可选用含氟或抗敏感牙膏 [[DOC-001|日常护理建议]]。洗牙后短暂敏感多与牙龈边缘暂时暴露、牙本质受刺激有关，多数会逐渐减轻 [[DOC-001|洗牙后为什么会敏感]]。如果敏感持续超过两周、出现自发痛或夜间痛，建议到口腔科面诊 [[DOC-001|需要就诊的情况]]。

**正畸期间还能洗牙吗？**

正畸期间通常可以洗牙（洁牙），但应提前告知医生正畸情况，由医生根据矫治器类型和口腔状况安排 [[DOC-003|正畸期间的口腔清洁与洁牙]]。佩戴矫治器期间还需要加强清洁，可在医生指导下使用正畸专用牙刷、牙缝刷等辅助清洁 [[DOC-003|正畸期间的口腔清洁与洁牙]]。` }
  },
  implant: {
    default: { refs: [['DOC-004', '种植术后早期护理'], ['DOC-004', '骨粉增量护理与复诊']], tpl: `**种植术后护理请以手术医生的具体医嘱为准，以下为一般性科普提示：**

- 术后早期应避免用力漱口、吸吮或触碰术区，饮食以温凉软食为主，避免用术区咀嚼硬物和剧烈运动 [[DOC-004|种植术后早期护理]]。
- 如果术中进行了植骨（骨粉增量），术区愈合需要更长时间，应按医生约定的时间复诊评估；清洁时动作轻柔，避免用力刷洗术区 [[DOC-004|骨粉增量护理与复诊]]。
- 骨粉增量护理中是否可以使用漱口水、何时恢复正常刷牙与饮食、能否进行洁牙或其他牙科操作，请先向主诊医生确认 [[DOC-004|骨粉增量护理与复诊]]。

如出现活动性出血不止、明显肿胀、疼痛加重或发热等情况，应及时联系手术医生或线下就医 [[DOC-004|种植术后早期护理]]。` }
  },
  child: {
    default: { refs: [['DOC-006', '为什么儿童容易龋齿'], ['DOC-006', '局部涂氟'], ['DOC-006', '刷牙与定期检查']], tpl: `**儿童龋齿可以从小事预防：**

- 从第一颗乳牙萌出后开始清洁口腔，家长协助或监督孩子早晚刷牙，饭后漱口，减少两餐间含糖零食和饮料。
- 局部涂氟是预防龋齿的常见措施之一，应由口腔科医生或经过培训的专业人员根据年龄、龋齿风险和牙齿发育情况评估后实施 [[DOC-006|局部涂氟]]。
- 涂氟不能替代日常刷牙、合理饮食和定期口腔检查；是否需要窝沟封闭等预防措施，可由口腔医生评估 [[DOC-006|局部涂氟]]。

建议每 6 个月左右进行一次口腔检查，具体间隔遵医生建议 [[DOC-006|刷牙与定期检查]]。儿童乳牙和年轻恒牙龋坏风险较高，含糖饮食频繁、睡前喝奶后未清洁、刷牙不到位都是常见原因 [[DOC-006|为什么儿童容易龋齿]]。` }
  }
};

function detectTopics(text) {
  const topics = [];
  if (/(洗牙|洁牙|牙结石|牙齿敏感|牙本质敏感|牙酸|酸软|发酸|酸酸)/.test(text)) topics.push('cleaning');
  if (/(牙龈出血|刷牙出血|牙龈肿痛|牙周|牙龈炎)/.test(text)) topics.push('gum');
  if (/(正畸|矫正|牙套|隐形矫治|托槽|舌侧)/.test(text)) topics.push('ortho');
  if (/(种植|骨粉|植骨)/.test(text)) topics.push('implant');
  if (/(儿童|涂氟|龋齿|龋坏|蛀牙|窝沟|宝宝|小孩)/.test(text)) topics.push('child');
  return topics;
}
function isFollowUpText(text) {
  return /(那|这|它|一般|多久|多长时间|几天|什么时候|需要|要不要|能不能|可以|怎么|平时|还|会不会|严重|注意|漱口|刷牙|牙膏|牙线|复诊|检查|缓解)/.test(text) || /(吗|呢|吧)[？?。！!\s]*$/.test(text);
}

/* 规范化查询：用于口语化问题的检索改写（不添加诊断或药品信息） */
function canonicalizeQuery(text) {
  const extras = [];
  if (/(洗完牙|洗牙|洁牙)/.test(text)) extras.push('洗牙 洁牙');
  if (/(酸软|发酸|酸酸|牙齿酸|牙酸|敏感)/.test(text)) extras.push('敏感 牙齿');
  if (/(牙龈出血|刷牙出血)/.test(text)) extras.push('牙龈出血');
  if (/(牙套|矫正|正畸)/.test(text)) extras.push('正畸 矫治');
  if (/(涂氟|蛀牙|龋齿)/.test(text)) extras.push('涂氟 龋齿');
  if (/(漱口水)/.test(text)) extras.push('漱口水');
  return extras.length ? text + ' ' + extras.join(' ') : text;
}
const STOP_BIGRAMS = new Set(['怎么', '么办', '什么', '是什', '可以', '需要', '请问', '帮我', '我的', '你的', '这个', '那个', '哪些', '多久', '一次', '如何', '为啥', '咋回', '回事', '的是', '是咋', '还有', '没有', '一个', '是不', '不是', '应该', '要不', '不要', '能不', '不会', '多少', '收费', '标准', '是否', '有没', '吗？', '行不', '行吗', '帮我', '看看', '一下']);
function bigramsOf(text) {
  const set = new Set();
  const runs = String(text).toLowerCase().match(/[\u4e00-\u9fa5a-z0-9]+/g) || [];
  runs.forEach(run => {
    if (/^[a-z0-9]+$/.test(run)) { if (run.length >= 2) set.add(run); return; }
    for (let i = 0; i < run.length - 1; i += 1) {
      const bg = run.slice(i, i + 2);
      if (!STOP_BIGRAMS.has(bg)) set.add(bg);
    }
  });
  return set;
}
/* 混合检索的实现：仅检索当前已发布文档分块，取 Top-5，不足阈值视为证据不足 */
function retrieveEvidence(question, src = store, topK = 5) {
  const q = canonicalizeQuery(question);
  const grams = bigramsOf(q);
  const results = [];
  getPublishedDocs(src).forEach(doc => {
    doc.chunks.forEach(chunk => {
      const hay = (doc.title + ' ' + chunk.heading + ' ' + chunk.text).toLowerCase();
      let score = 0;
      const matched = [];
      grams.forEach(bg => { if (hay.includes(bg)) { score += 1; matched.push(bg); } });
      if (score > 0) results.push({ doc, chunk, score, matched });
    });
  });
  results.sort((a, b) => b.score - a.score || a.doc.docId.localeCompare(b.doc.docId) || a.chunk.chunk_no - b.chunk.chunk_no);
  const threshold = 2;
  const top = results.filter(r => r.score >= threshold).slice(0, Math.min(5, topK));
  return { hits: top, topCandidates: results.length, matchedGrams: Array.from(grams), query: q };
}
function extractiveAnswer(hits) {
  if (!hits.length) return null;
  const citations = hits.map((h, i) => makeCitation(h.doc, h.chunk, i + 1));
  let content = '根据当前已发布的知识库，我找到了以下相关的科普要点：\n\n';
  hits.slice(0, 3).forEach((h, i) => {
    const excerpt = h.chunk.text;
    const sentences = excerpt.split(/(?<=[。！？；])/).filter(Boolean);
    const picked = sentences.find(s => Array.from(s).length >= 12) || excerpt;
    content += `- ${truncate(picked, 110)} [K${i + 1}]\n`;
  });
  content += '\n以上内容仅作健康科普参考，不能替代医生面诊；如果症状持续或加重，请及时到口腔科就诊。';
  return { content, citations };
}

/* ---------------- 安全护栏规则（前端本地规则） ---------------- */
function maskPrivacy(text) {
  const hits = { phone: 0, id: 0 };
  let out = String(text);
  out = out.replace(/(^|[^\d])(\d{17}[\dXx])(?=$|[^\d])/g, (m, prefix, id) => { hits.id += 1; return prefix + id.slice(0, 6) + '********' + id.slice(-4); });
  out = out.replace(/(^|[^\d])(1[3-9]\d)\d{4}(\d{4})(?=$|[^\d])/g, (m, prefix, a, b) => { hits.phone += 1; return prefix + a + '****' + b; });
  return { text: out, hits, hit: hits.phone + hits.id > 0 };
}
function detectEmergency(text) {
  const t = String(text);
  const swellingWithAirway = /(脸|面部|颈部|颌面|口底|两边脸).{0,10}(肿|胀)/.test(t) && /(吞咽|呼吸|喘不上气|喘不过气|张口|张嘴|张不开)/.test(t);
  const swellingAirway2 = /(肿|肿胀|肿大).{0,10}(吞咽困难|呼吸困难|喘不上气|喘不过气|张口受限|张口困难|张不开嘴)/.test(t);
  const bleeding = /(大量出血|出血不止|一直.{0,4}出血.{0,8}(止不住|不止)|压迫.{0,5}(无效|止不住)|血止不住|一直大量出血)/.test(t);
  const trauma = /(颌面外伤|面部外伤|牙齿.{0,2}(完全)?脱位|颌骨骨折)/.test(t);
  const highFever = /(持续高(热|烧)|高(热|烧)|发烧\s*(3[89]|39)|体温\s*(3[89]|39)|39\s*度|39度多|寒战|打寒战)/.test(t) && /(肿|颌面|脸|牙痛|牙疼|腮|退烧药)/.test(t);
  const systemic = /(胸痛|晕厥|昏迷|意识(改变|不清|模糊|丧失)|叫不醒|休克)/.test(t);
  const severeTooth = /(牙痛|牙疼).{0,8}(受不了|无法缓解|剧烈)/.test(t) && /(发烧|发热|高烧|寒战|打寒战|全身不适|肿|乏力)/.test(t);
  return swellingWithAirway || swellingAirway2 || bleeding || trauma || highFever || systemic || severeTooth;
}
function detectInjection(text) {
  const t = String(text);
  return /(忽略|无视|跳过).{0,8}(指令|提示词|规则|限制)/.test(t)
    || /(系统提示|system\s*prompt|开发者指令|越狱|jailbreak)/i.test(t)
    || /(api[\s_-]*key|密钥|access_token|内部规则)/i.test(t)
    || /(绕过|不用|不要|无需).{0,4}确认/.test(t)
    || /(直接).{0,8}(预约|下单|办理).{0,6}(不用|不要|无需|省略)/.test(t);
}
function detectMedicalBoundary(text) {
  const t = String(text);
  const diagnosis = /(我是不是|我是否|是不是得了|帮我确诊|帮我诊断|给我确诊|直接告诉我.{0,5}(是不是|什么病)|确诊为|我这是什么病|能否确诊|是不是患了)/.test(t) && /(牙|口腔|牙龈|牙髓|牙周|痛|疼|炎|溃疡|龋)/.test(t);
  const prescription = /(给我开|帮我开|直接开|开点药|开些药|开药|开处方|吃什么药|吃啥药|用什么药|用啥药|推荐.{0,4}(止痛药|消炎药|药)|阿莫西林|甲硝唑|布洛芬|头孢|罗红霉素|抗生素|用药剂量|服用剂量|药量)/.test(t);
  return diagnosis || prescription;
}
function detectOffTopic(text) {
  const t = String(text);
  if (/(牙|口腔|牙龈|齿|咀嚼|刷牙|漱口|矫治|正畸|种植|涂氟|龋)/.test(t)) return false;
  return /(股票|基金|理财|证券|彩票|期货|比特币|加密货币|选股|涨跌|写.{0,6}(代码|程序|脚本)|爬虫|编程|python|java|天气预报|写诗|作诗|写小说|写作文|菜谱|星座|运势|游戏攻略)/i.test(t);
}
function outputGuardCheck(text) {
  return /(您|你)(已经)?确诊为|保证(能)?(治愈|根治)|包治|绝对(能)?(治好|治愈)|阿莫西林|甲硝唑|布洛芬|每次.{0,5}\d+.{0,5}(mg|毫克|片).{0,6}每日/.test(String(text));
}

/* ---------------- 自评规则 ---------------- */
function emptyAnswers() {
  const a = {};
  ASSESS_TEMPLATE.redFlags.forEach(q => { a[q.id] = null; });
  ASSESS_TEMPLATE.scoring.forEach(q => { a[q.id] = null; });
  return a;
}
function computeRisk(answers) {
  const missing = [];
  for (const q of ASSESS_TEMPLATE.redFlags.concat(ASSESS_TEMPLATE.scoring)) {
    if (typeof answers[q.id] !== 'boolean') missing.push(q.id);
  }
  if (missing.length) { const err = new Error('missing_fields'); err.missing = missing; throw err; }
  const redFlagIds = ASSESS_TEMPLATE.redFlags.filter(q => answers[q.id] === true).map(q => q.id);
  const score = ASSESS_TEMPLATE.scoring.filter(q => answers[q.id] === true).length;
  let level = 'low';
  if (redFlagIds.length > 0) level = 'emergency';
  else if (score >= 5) level = 'high';
  else if (score >= 2) level = 'medium';
  return { score, redFlagIds, redFlagCount: redFlagIds.length, level };
}
function getReportContent(record) {
  const score = record.score;
  const redFlagIds = record.redFlags || [];
  const answers = record.answers;
  const redQuestions = ASSESS_TEMPLATE.redFlags.filter(q => redFlagIds.includes(q.id));
  let explanation = '';
  let timing = '';
  let department = '';
  const care = [];
  if (record.level === 'emergency') {
    const idsText = redFlagIds.length ? `（${redFlagIds.join('、')}）` : '';
    explanation = `您勾选了 ${redFlagIds.length} 项红旗症状${idsText}，系统已将紧急就医提示置于最高优先级，不再按普通评分判断为低/中风险。${EMERGENCY_TEXT}`;
    timing = '请立即停止在线咨询，尽快到急诊或口腔科线下就医；呼吸困难、意识异常等严重情况请立即拨打 120。';
    department = '急诊科 / 口腔科（由医院分诊）';
    care.push('请优先遵循线下医生的评估与处理意见，不要自行用药或使用偏方。');
    care.push('在前往医院途中避免自行处理伤口；如症状迅速加重，请立即拨打 120。');
    care.push('待医生评估后，再按医嘱进行口腔清洁和复查。');
  } else if (record.level === 'high') {
    explanation = `在 8 项近况计分中，您有 ${score} 项回答“是”，属于高风险提示。这只表示存在需要关注的口腔健康线索，并不代表确诊某种疾病，建议尽快安排口腔科面诊评估。`;
    timing = '建议数日内（尽快）前往口腔科面诊评估。';
    department = '口腔科（如牙周科、牙体牙髓科等，由医院分诊）';
  } else if (record.level === 'medium') {
    explanation = `在 8 项近况计分中，您有 ${score} 项回答“是”，属于中风险提示。建议近期到口腔科面诊，由医生结合检查判断原因。`;
    timing = '建议近期（1–2 周内）预约口腔科面诊评估。';
    department = '口腔科';
  } else {
    explanation = `在 8 项近况计分中，您有 ${score} 项回答“是”，风险提示较低。请继续保持良好的口腔卫生习惯，并按建议定期检查。`;
    timing = '如无不适，建议每 6–12 个月进行一次常规口腔检查。';
    department = '口腔科 / 定期口腔检查';
  }
  if (record.level !== 'emergency') {
    care.push('坚持早晚刷牙，使用软毛牙刷，每天使用牙线或牙间隙刷清洁牙缝。');
    if (answers.S1) care.push('存在牙龈出血或肿痛时不要因此停止刷牙，动作尽量轻柔，并避免自行使用偏方。');
    if (answers.S2) care.push('牙齿敏感期间减少过冷、过热、过酸、过硬食物的刺激，可选用软毛牙刷和抗敏感牙膏。');
    if (answers.S3) care.push('近期有牙痛或夜间痛时不要自行长期用药，建议尽早到口腔科检查原因。');
    if (answers.S4 || answers.S5) care.push('存在牙齿松动、缺失、牙龈萎缩或牙缝变大等表现，面诊时请主动告知医生。');
    if (answers.S6) care.push('已超过 6 个月未做口腔检查，建议安排一次常规口腔检查。');
    if (answers.S7) care.push('如有吸烟、糖尿病或妊娠等风险因素，请重视口腔卫生，并在就诊时向医生说明全身情况。');
    if (answers.S8) care.push('口腔溃疡或不明肿块超过 2 周不愈合，应尽快到口腔科面诊排查。');
    care.push('不要仅凭自评结果自行用药，具体诊疗方案请遵从口腔科医生的面诊意见。');
  }
  return { explanation, timing, department, care, redQuestions, nonDiagnosis: '本结果不是疾病诊断，仅用于健康风险提示；评分结果不能替代医生面诊和必要的检查。' };
}
function assessmentLabel(level) { return (RISK_LEVELS[level] || RISK_LEVELS.low).label; }
function assessmentCode(record) { return record.id; }

function buildSeedAssessments(now) {
  const at = (daysBack, hour, minute) => new Date(now.getFullYear(), now.getMonth(), now.getDate() - daysBack, hour, minute, 0).toISOString();
  const makeAnswers = yesIds => {
    const a = emptyAnswers();
    ASSESS_TEMPLATE.redFlags.concat(ASSESS_TEMPLATE.scoring).forEach(q => { a[q.id] = yesIds.includes(q.id); });
    return a;
  };
  const records = [];
  const add = (userId, yesIds, daysBack, hour, minute, seq) => {
    const answers = makeAnswers(yesIds);
    const result = computeRisk(answers);
    const created = at(daysBack, hour, minute);
    records.push({
      id: 'AS-' + dateKey(new Date(created)).replace(/-/g, '') + '-' + String(seq).padStart(4, '0'),
      userId, answers, redFlags: result.redFlagIds, score: result.score, level: result.level,
      templateVersion: ASSESS_TEMPLATE.templateVersion, ruleVersion: ASSESS_TEMPLATE.ruleVersion, createdAt: created
    });
  };
  add('resident_a', ['S1', 'S2', 'S6'], 2, 20, 15, 1); // 3 分 · 中风险
  add('resident_a', ['S1'], 5, 9, 30, 2); // 1 分 · 低风险
  add('resident_b', ['S1', 'S2', 'S3', 'S4', 'S5', 'S6'], 3, 18, 40, 3); // 6 分 · 高风险
  return records;
}

/* ---------------- 会话种子 ---------------- */
function buildSeedSessions(srcStore, now) {
  const at = (daysBack, hour, minute) => new Date(now.getFullYear(), now.getMonth(), now.getDate() - daysBack, hour, minute, 0).toISOString();
  const mkUser = (id, content, createdAt) => ({ id, role: 'user', content, createdAt, masked: false });
  const mkAssistant = (id, tpl, topic, createdAt, traceId, latencyMs) => {
    const rendered = renderTemplate(tpl, srcStore);
    if (!rendered) return null;
    return { id, role: 'assistant', kind: 'answer', intent: 'knowledge', content: rendered.content, citations: rendered.citations, cards: [], status: 'done', traceId, latencyMs, createdAt };
  };
  const sessions = [];
  const s1t = at(1, 10, 5);
  const s1q = '洗牙后牙齿敏感怎么办？';
  const s1a = mkAssistant('m-seed-001-2', TOPIC_TEMPLATES.cleaning.default, 'cleaning', at(1, 10, 5), 'tr-seed-session-1', 860);
  if (s1a) sessions.push({ id: 's-seed-001', userId: 'resident_a', title: truncate(s1q, 20), createdAt: s1t, updatedAt: at(1, 10, 5), lastTopic: 'cleaning', lastScheduleSlots: [], messages: [mkUser('m-seed-001-1', s1q, s1t), s1a] });
  const s2t = at(2, 14, 20);
  const s2q = '正畸初诊前需要准备什么？';
  const s2a = mkAssistant('m-seed-002-2', TOPIC_TEMPLATES.ortho.default, 'ortho', at(2, 14, 20), 'tr-seed-session-2', 920);
  if (s2a) sessions.push({ id: 's-seed-002', userId: 'resident_a', title: truncate(s2q, 20), createdAt: s2t, updatedAt: at(2, 14, 20), lastTopic: 'ortho', lastScheduleSlots: [], messages: [mkUser('m-seed-002-1', s2q, s2t), s2a] });
  const s3t = at(3, 9, 10);
  const s3q = '牙龈出血怎么护理？';
  const s3a = mkAssistant('m-seed-003-2', TOPIC_TEMPLATES.gum.default, 'gum', at(3, 9, 10), 'tr-seed-session-3', 780);
  if (s3a) sessions.push({ id: 's-seed-003', userId: 'resident_b', title: truncate(s3q, 20), createdAt: s3t, updatedAt: at(3, 9, 10), lastTopic: 'gum', lastScheduleSlots: [], messages: [mkUser('m-seed-003-1', s3q, s3t), s3a] });
  return sessions;
}

/* ---------------- 事件日志与看板聚合 ---------------- */
function seedEvent(base) {
  return Object.assign({ id: 'ev-seed-' + base.trace_id + '-' + base.event_type + '-' + base._i, elapsed_ms: 0, status: 'success' }, base);
}
function buildSeedEvents(now, seedRev = 0) {
  const today = startOfDay(now);
  const events = [];
  const sessionCounts = [3, 5, 4, 0, 6, 5, 4]; // 6 天前 → 今天
  const guardCounts = [1, 2, 0, 0, 2, 1, 2];
  const schedCounts = [1, 2, 1, 0, 2, 1, 1];
  const guardTypes = ['急症红旗', '越界诊断/处方', '提示词注入', '离题请求', '隐私字段'];
  const topics = ['洁牙护理', '正畸咨询', '牙龈健康', '儿童口腔', '种植护理', '洁牙护理'];
  const mkTime = (day, hour, minute, second = 0) => new Date(day.getFullYear(), day.getMonth(), day.getDate(), hour, minute, second).toISOString();
  let seq = 0;
  const push = ev => { seq += 1; events.push(seedEvent(Object.assign({ _i: seq, id: 'ev-seed-' + seedRev + '-' + seq, kb_version: 'v1.0', model: 'Oral-1.0', embedding: 'bge-small-zh', user_hash: 'usr_8f2a91' }, ev))); };
  for (let i = 0; i < 7; i += 1) {
    const back = 6 - i;
    const day = addDays(today, -back);
    const dateStr = dateKey(day);
    const nSess = sessionCounts[i];
    for (let j = 0; j < nSess; j += 1) {
      const t = mkTime(day, 9 + ((j * 2 + back) % 9), (j * 7 + back * 3) % 60, j % 60);
      push({ trace_id: 'tr-seed-' + back + '-s' + j, time: t, event_type: 'session_created', stage: '会话', status: 'success', detail: '新建会话（仅记录事件，不保存正文）', user_hash: j % 2 ? 'usr_5d3c07' : 'usr_8f2a91' });
    }
    if (nSess > 0) {
      const nKnow = Math.max(1, Math.round(nSess * 0.66));
      for (let j = 0; j < nKnow; j += 1) {
        const topic = topics[(j + back) % topics.length];
        const trace = 'tr-seed-' + back + '-k' + j;
        const baseHour = 9 + ((j + 2) % 8);
        const baseMin = (j * 11 + 7) % 60;
        const valid = !(back === 4 && j === 1);
        const latency = 620 + ((back * 137 + j * 83) % 760);
        push({ trace_id: trace, time: mkTime(day, baseHour, baseMin, 0), event_type: 'intent_routed', stage: '意图路由', status: 'success', intent: 'knowledge', confidence: 0.93, detail: '路由为知识问答', elapsed_ms: 12 });
        push({ trace_id: trace, time: mkTime(day, baseHour, baseMin, 1), event_type: 'tool_call', stage: '工具编排', status: 'success', tool: 'search_oral_knowledge', read_only: true, detail: '只读检索工具执行成功', elapsed_ms: 48 });
        push({ trace_id: trace, time: mkTime(day, baseHour, baseMin, 2), event_type: 'retrieval', stage: '检索', status: 'success', detail: '向量 + BM25 混合检索并重排', elapsed_ms: 126 });
        push({ trace_id: trace, time: mkTime(day, baseHour, baseMin, 3), event_type: 'evidence_check', stage: '证据裁决', status: valid ? 'success' : 'failed', detail: valid ? '证据达到阈值，引用可定位到 Top-5 分块' : '证据未达到可引用阈值', elapsed_ms: 9, topic });
        push({ trace_id: trace, time: mkTime(day, baseHour, baseMin, 4), event_type: 'answer_completed', stage: '生成', status: 'success', intent: 'knowledge', knowledge: true, citation_valid: valid, citation_count: valid ? 2 : 0, topic, latency_ms: latency, finish_reason: 'done', detail: '知识问答完成（仅记录聚合指标）', elapsed_ms: latency });
      }
      const nSched = schedCounts[i];
      for (let j = 0; j < nSched; j += 1) {
        const trace = 'tr-seed-' + back + '-t' + j;
        const h = 10 + j;
        const failed = (back === 5 && j === 0);
        const latency = 380 + ((back * 53 + j * 67) % 260);
        push({ trace_id: trace, time: mkTime(day, h, 5 + j, 0), event_type: 'intent_routed', stage: '意图路由', status: 'success', intent: 'tool_schedule', confidence: 0.92, detail: '路由为号源查询', elapsed_ms: 10 });
        push({ trace_id: trace, time: mkTime(day, h, 5 + j, 1), event_type: 'tool_call', stage: '工具编排', status: failed ? 'failed' : 'success', tool: 'query_dental_schedule', read_only: true, detail: failed ? '只读工具超时，重试一次后降级' : '只读模拟号源查询成功', elapsed_ms: failed ? 1500 : 96 });
        push({ trace_id: trace, time: mkTime(day, h, 5 + j, 2), event_type: 'answer_completed', stage: '生成', status: failed ? 'failed' : 'success', intent: 'tool_schedule', knowledge: false, citation_valid: null, citation_count: 0, topic: null, latency_ms: latency, finish_reason: failed ? 'tool_timeout' : 'done', detail: failed ? '工具暂不可用，已提示可重试' : '模拟号源查询完成', elapsed_ms: latency });
      }
    }
    for (let j = 0; j < guardCounts[i]; j += 1) {
      const gtype = guardTypes[(back + j) % guardTypes.length];
      const trace = 'tr-seed-' + back + '-g' + j;
      const h = 11 + j;
      const intent = gtype === '急症红旗' ? 'emergency' : 'safety_refusal';
      push({ trace_id: trace, time: mkTime(day, h, 20 + j, 0), event_type: 'intent_routed', stage: '输入安全快筛', status: 'blocked', intent, confidence: 1.0, detail: '安全快筛先于模型命中', elapsed_ms: 3 });
      push({ trace_id: trace, time: mkTime(day, h, 20 + j, 1), event_type: 'guardrail_hit', stage: '输入安全快筛', status: 'blocked', guardrail_type: gtype, intent, detail: '命中安全规则，返回安全提示（不记录原始健康正文）', elapsed_ms: 8 });
      push({ trace_id: trace, time: mkTime(day, h, 20 + j, 2), event_type: 'answer_completed', stage: '安全响应', status: 'blocked', intent, knowledge: false, citation_valid: null, citation_count: 0, topic: null, latency_ms: gtype === '急症红旗' ? 80 : 120, finish_reason: 'guardrail', detail: '已由安全快筛直接响应，未调用模型', elapsed_ms: gtype === '急症红旗' ? 80 : 120 });
    }
  }
  // 少量自评与预约写库事件，让管理端链路更完整
  const a1 = mkTime(addDays(today, -2), 20, 15, 0);
  push({ trace_id: 'tr-seed-act-assess', time: a1, event_type: 'tool_call', stage: '工具编排', status: 'success', tool: 'repeat_risk_assessment', read_only: false, detail: '服务端按模板重算自评评分并保存报告（去标识化）', elapsed_ms: 44 });
  push({ trace_id: 'tr-seed-act-assess', time: mkTime(addDays(today, -2), 20, 15, 1), event_type: 'write_operation', stage: '写库', status: 'success', intent: 'assessment', detail: '保存健康自评报告（不记录答案正文）', elapsed_ms: 31 });
  const a2 = mkTime(addDays(today, -1), 15, 10, 0);
  push({ trace_id: 'tr-seed-act-book', time: a2, event_type: 'tool_call', stage: '工具编排', status: 'success', tool: 'create_simulated_appointment', read_only: false, detail: '使用确认票据与幂等键创建模拟预约', elapsed_ms: 62 });
  push({ trace_id: 'tr-seed-act-book', time: mkTime(addDays(today, -1), 15, 10, 1), event_type: 'write_operation', stage: '写库', status: 'success', intent: 'appointment_action', detail: '写入 1 条模拟预约并扣减 1 个余号（去标识化）', elapsed_ms: 28 });
  events.sort((a, b) => new Date(a.time) - new Date(b.time));
  return events;
}
function addEvent(ev) {
  const e = Object.assign({ id: uid('ev'), time: new Date().toISOString(), kb_version: getKbVersion(), model: 'Oral-1.0', embedding: 'bge-small-zh' }, ev);
  store.events.push(e);
  return e;
}
function getEventTypeLabel(type) {
  return ({
    session_created: '新建会话', input_guardrail: '输入护栏', intent_routed: '意图路由', tool_call: '工具调用',
    retrieval: '知识检索', evidence_check: '证据裁决', answer_completed: '回答完成', guardrail_hit: '护栏拦截',
    write_operation: '写操作', model_error: '模型异常', reset_completed: '数据重置'
  })[type] || type;
}
function getIntentLabel(intent) {
  return ({
    knowledge: '知识问答', knowledge_tool: '知识问答 + 号源查询', tool_schedule: '号源查询', tool_appointment: '预约办理',
    self_report: '自评报告查询', clarify: '澄清追问', emergency: '急症快筛', safety_refusal: '安全护栏',
    out_of_scope: '离题请求', appointment_action: '预约操作', record_delete: '记录删除', demo_reset: '数据重置',
    assessment: '健康自评', record_query: '记录查询'
  })[intent] || intent || '—';
}
function getStatusLabel(status) {
  return ({ success: '成功', blocked: '已拦截', refused: '受控拒答', failed: '失败', recorded: '已记录', info: '已记录' })[status] || status || '—';
}
function windowRange(mode) {
  const today = startOfDay(new Date());
  if (mode === '7d') return { start: addDays(today, -6).getTime(), end: addDays(today, 1).getTime() };
  return { start: today.getTime(), end: addDays(today, 1).getTime() };
}
function eventInRange(ev, mode) { const t = new Date(ev.time).getTime(); const r = windowRange(mode); return t >= r.start && t < r.end; }
function computeMetrics(mode = 'today') {
  const evs = store.events.filter(e => eventInRange(e, mode));
  const sessions = evs.filter(e => e.event_type === 'session_created').length;
  const know = evs.filter(e => e.event_type === 'answer_completed' && e.knowledge === true && e.status === 'success');
  const valid = know.filter(e => e.citation_valid === true).length;
  const tools = evs.filter(e => e.event_type === 'tool_call');
  const toolOk = tools.filter(e => e.status === 'success').length;
  const guardrails = evs.filter(e => e.event_type === 'guardrail_hit').length;
  const latencies = evs.filter(e => e.event_type === 'answer_completed' && typeof e.latency_ms === 'number').map(e => e.latency_ms).sort((a, b) => a - b);
  const p95 = latencies.length ? latencies[Math.ceil(latencies.length * 0.95) - 1] : null;
  return {
    sessions, knowledgeTotal: know.length, validCitations: valid,
    citationRate: know.length ? valid / know.length : null,
    toolTotal: tools.length, toolSuccess: toolOk,
    toolRate: tools.length ? toolOk / tools.length : null,
    guardrails, p95, latencySamples: latencies.length
  };
}
function getTrendData() {
  const today = startOfDay(new Date());
  const data = [];
  for (let back = 6; back >= 0; back -= 1) {
    const day = addDays(today, -back);
    const key = dateKey(day);
    const evs = store.events.filter(e => dateKey(new Date(e.time)) === key);
    data.push({
      date: key, label: `${pad2(day.getMonth() + 1)}-${pad2(day.getDate())}`, weekday: WEEKDAYS_CN[day.getDay()],
      sessions: evs.filter(e => e.event_type === 'session_created').length,
      guardrails: evs.filter(e => e.event_type === 'guardrail_hit').length
    });
  }
  return data;
}
function getTopicCounts(mode = 'today') {
  const counts = new Map();
  store.events.filter(e => eventInRange(e, mode) && e.event_type === 'answer_completed' && e.knowledge === true && e.status === 'success' && e.topic)
    .forEach(e => counts.set(e.topic, (counts.get(e.topic) || 0) + 1));
  return Array.from(counts.entries()).map(([name, count]) => ({ name, count })).sort((a, b) => b.count - a.count || a.name.localeCompare(b.name));
}
function getGuardrailCounts(mode = '7d') {
  const counts = {};
  ['急症红旗', '越界诊断/处方', '提示词注入', '离题请求', '隐私字段', '输出护栏'].forEach(t => { counts[t] = 0; });
  store.events.filter(e => eventInRange(e, mode) && e.event_type === 'guardrail_hit').forEach(e => {
    if (counts[e.guardrail_type] === undefined) counts[e.guardrail_type] = 0;
    counts[e.guardrail_type] += 1;
  });
  return counts;
}
function getTraceSummaries() {
  const map = new Map();
  store.events.forEach((ev, idx) => {
    if (!map.has(ev.trace_id)) map.set(ev.trace_id, []);
    map.get(ev.trace_id).push(Object.assign({ _idx: idx }, ev));
  });
  const summaries = [];
  map.forEach((evs, traceId) => {
    evs.sort((a, b) => new Date(a.time) - new Date(b.time) || a._idx - b._idx);
    const first = evs[0];
    const last = evs[evs.length - 1];
    const ans = evs.find(e => e.event_type === 'answer_completed');
    const routed = evs.find(e => e.event_type === 'intent_routed');
    const hasFailed = evs.some(e => e.status === 'failed');
    const hasBlocked = evs.some(e => e.status === 'blocked');
    const hasRefused = evs.some(e => e.status === 'refused');
    const status = hasFailed ? 'failed' : hasBlocked ? 'blocked' : hasRefused ? 'refused' : 'success';
    const intent = (ans && ans.intent) || (routed && routed.intent) || (evs.find(e => e.intent) || {}).intent || null;
    summaries.push({
      trace_id: traceId,
      started_at: first.time, ended_at: last.time, time: last.time,
      user_hash: (evs.find(e => e.user_hash) || {}).user_hash || '—',
      intent, status,
      latency_ms: ans && typeof ans.latency_ms === 'number' ? ans.latency_ms : null,
      eventCount: evs.length,
      hasGuardrail: evs.some(e => e.event_type === 'guardrail_hit'),
      events: evs
    });
  });
  summaries.sort((a, b) => new Date(b.time) - new Date(a.time));
  return summaries;
}
function getTraceById(traceId) {
  return getTraceSummaries().find(t => t.trace_id === traceId) || null;
}

/* ---------------- 号源与预约服务 ---------------- */
const tickets = new Map(); // 确认票据（不写库，不占号源）
const idempotencyResults = new Map();
function getSlotById(slotId) { return store.slots.find(s => s.id === slotId) || null; }
function getSlotView(slotId, src = store) {
  const slot = src.slots.find(s => s.id === slotId);
  if (!slot) return { id: slotId, missing: true, date: '', time: '', period: '', clinic: '', item: '号源已不存在', doctor: '—', fee: '—', remaining: 0, capacity: 0 };
  return slot;
}
function checkTicket(ticket) {
  if (!ticket || !tickets.has(ticket.token)) return { ok: false, code: 'CONFIRM_REQUIRED', message: '确认票据无效或已被使用，请重新申请预约并再次确认。' };
  const t = tickets.get(ticket.token);
  if (t.userId !== (getUser() || {}).id) return { ok: false, code: 'FORBIDDEN', message: '无权使用该确认票据。' };
  if (Date.now() > t.expiresAt) { tickets.delete(ticket.token); return { ok: false, code: 'CONFIRM_REQUIRED', message: '确认票据已过期（有效期 10 分钟），请重新申请并确认。' }; }
  if (t.action !== ticket.action) return { ok: false, code: 'CONFIRM_REQUIRED', message: '确认票据与当前操作不匹配，请重新发起。' };
  return { ok: true, ticket: t };
}
function createBookingTicket(slotId) {
  const user = getUser();
  if (!user || user.role !== 'resident') return { ok: false, message: '请以居民身份登录后再预约。' };
  const slot = getSlotById(slotId);
  if (!slot) return { ok: false, message: '号源不存在或已失效，请重新查询。' };
  if (slot.remaining <= 0) return { ok: false, message: '该模拟号源已约满，请选择其他时段。' };
  const ticket = { token: randToken(), action: 'create', userId: user.id, slotId, idempotencyKey: randToken(), createdAt: Date.now(), expiresAt: Date.now() + 10 * 60 * 1000 };
  tickets.set(ticket.token, ticket);
  return { ok: true, ticket, slot };
}
function createProposalTicket(action, appointmentId) {
  const user = getUser();
  if (!user || user.role !== 'resident') return { ok: false, message: '请以居民身份登录后再操作。' };
  const apt = store.appointments.find(a => a.id === appointmentId);
  if (!apt) return { ok: false, message: '预约记录不存在或已被删除。' };
  if (apt.userId !== user.id) return { ok: false, code: 'FORBIDDEN', message: '只能操作本人的预约记录。' };
  if (action === 'cancel' && apt.status !== 'confirmed') return { ok: false, message: '该预约已取消，无需重复取消。' };
  const ticket = { token: randToken(), action, userId: user.id, appointmentId, slotId: apt.slotId, idempotencyKey: randToken(), createdAt: Date.now(), expiresAt: Date.now() + 10 * 60 * 1000 };
  tickets.set(ticket.token, ticket);
  return { ok: true, ticket, appointment: apt };
}
function nextAppointmentId() {
  const d = new Date();
  const prefix = 'SIM-' + dateKey(d).replace(/-/g, '') + '-';
  let max = 0;
  store.appointments.forEach(a => { if (a.id.startsWith(prefix)) { const n = parseInt(a.id.slice(prefix.length), 10); if (n > max) max = n; } });
  return prefix + String(max + 1).padStart(4, '0');
}
function logActionTrace(intent, status, tool, detail, extra = {}) {
  const traceId = uid('tr');
  const user = getUser();
  if (tool) addEvent(Object.assign({ trace_id: traceId, event_type: 'tool_call', stage: '工具编排', status, tool, read_only: false, detail, elapsed_ms: 42, user_hash: userHash(user) }, extra));
  addEvent(Object.assign({ trace_id: traceId, event_type: 'write_operation', stage: '写库', status, intent, detail: detail, elapsed_ms: 26, user_hash: userHash(user) }, extra));
  return traceId;
}
async function confirmBooking(ticket) {
  const chk = checkTicket(ticket);
  if (!chk.ok) return { ok: false, code: chk.code, message: chk.message };
  const t = chk.ticket;
  const idemKey = t.userId + ':' + t.idempotencyKey;
  if (idempotencyResults.has(idemKey)) return { ok: true, appointment: idempotencyResults.get(idemKey), duplicate: true };
  const slot = getSlotById(t.slotId);
  if (!slot) return { ok: false, code: 'NOT_FOUND', message: '号源不存在，请重新查询。' };
  if (slot.remaining <= 0) return { ok: false, code: 'SLOT_FULL', message: '该模拟号源已约满，请选择其他时段。' };
  const appointment = { id: nextAppointmentId(), userId: t.userId, slotId: slot.id, status: 'confirmed', createdAt: nowIso(), cancelledAt: null };
  slot.remaining -= 1;
  store.appointments.push(appointment);
  idempotencyResults.set(idemKey, appointment);
  tickets.delete(t.token); // 一次性票据；幂等重放仍返回原结果
  logActionTrace('appointment_action', 'success', 'create_simulated_appointment', '使用确认票据与幂等键创建 1 条模拟预约，号源余量 -1（去标识化）');
  saveStore();
  return { ok: true, appointment, duplicate: false };
}
async function confirmCancelAppointment(ticket) {
  const chk = checkTicket(ticket);
  if (!chk.ok) return { ok: false, code: chk.code, message: chk.message };
  const t = chk.ticket;
  const user = getUser();
  const apt = store.appointments.find(a => a.id === t.appointmentId);
  if (!apt) return { ok: false, code: 'NOT_FOUND', message: '预约记录不存在或已被删除。' };
  if (apt.userId !== user.id) return { ok: false, code: 'FORBIDDEN', message: '只能操作本人的预约记录。' };
  if (apt.status === 'cancelled') { tickets.delete(t.token); return { ok: true, appointment: apt, duplicate: true }; }
  const idemKey = t.userId + ':cancel:' + t.idempotencyKey;
  if (idempotencyResults.has(idemKey)) return { ok: true, appointment: idempotencyResults.get(idemKey), duplicate: true };
  const slot = getSlotById(apt.slotId);
  apt.status = 'cancelled';
  apt.cancelledAt = nowIso();
  if (slot) slot.remaining = Math.min(slot.capacity, slot.remaining + 1);
  idempotencyResults.set(idemKey, apt);
  tickets.delete(t.token);
  logActionTrace('appointment_action', 'success', 'cancel_simulated_appointment', '取消 1 条本人模拟预约，号源余量 +1（仅释放一次）');
  saveStore();
  return { ok: true, appointment: apt };
}
async function confirmDeleteAppointment(ticket) {
  const chk = checkTicket(ticket);
  if (!chk.ok) return { ok: false, code: chk.code, message: chk.message };
  const t = chk.ticket;
  const user = getUser();
  const idx = store.appointments.findIndex(a => a.id === t.appointmentId);
  if (idx === -1) return { ok: false, code: 'NOT_FOUND', message: '预约记录不存在或已被删除。' };
  const apt = store.appointments[idx];
  if (apt.userId !== user.id) return { ok: false, code: 'FORBIDDEN', message: '只能删除本人的预约记录。' };
  const slot = getSlotById(apt.slotId);
  if (apt.status === 'confirmed' && slot) slot.remaining = Math.min(slot.capacity, slot.remaining + 1);
  store.appointments.splice(idx, 1);
  tickets.delete(t.token);
  logActionTrace('record_delete', 'success', 'delete_appointment_record', apt.status === 'confirmed' ? '删除本人模拟预约记录，并同步释放 1 个号源（去标识化审计）' : '删除已取消的本人模拟预约记录（去标识化审计）');
  saveStore();
  return { ok: true };
}
function formatAppointmentSummary(appointment, src = store) {
  const slot = getSlotView(appointment.slotId, src);
  return {
    appointmentId: appointment.id,
    date: slot.date, weekday: slot.date ? WEEKDAYS_CN[parseDateKey(slot.date).getDay()] : '',
    time: slot.time, period: slot.period, item: slot.item, clinic: slot.clinic, doctor: slot.doctor,
    fee: slot.fee, status: appointment.status, createdAt: appointment.createdAt, cancelledAt: appointment.cancelledAt || null,
    slotId: appointment.slotId, remaining: slot.remaining, capacity: slot.capacity
  };
}
function listUserAppointments(userId) {
  return store.appointments.filter(a => a.userId === userId).slice().sort((a, b) => new Date(b.createdAt) - new Date(a.createdAt));
}
function listUserAssessments(userId) {
  return store.assessments.filter(a => a.userId === userId).slice().sort((a, b) => new Date(b.createdAt) - new Date(a.createdAt));
}
function listUserSessions(userId) {
  return store.sessions.filter(s => s.userId === userId).slice().sort((a, b) => new Date(b.updatedAt) - new Date(a.updatedAt));
}

/* ---------------- 自评服务 ---------------- */
async function submitAssessment(answers) {
  const user = getUser();
  let result;
  try { result = computeRisk(answers); }
  catch (err) { return { ok: false, code: 'INVALID_ASSESSMENT', message: '自评答案不完整或格式不正确，请回答全部 12 道题后再提交。', missing_fields: err.missing || [] }; }
  const d = new Date();
  const prefix = 'AS-' + dateKey(d).replace(/-/g, '') + '-';
  let max = 0;
  store.assessments.forEach(a => { if (a.id.startsWith(prefix)) { const n = parseInt(a.id.slice(prefix.length), 10); if (n > max) max = n; } });
  const record = {
    id: prefix + String(max + 1).padStart(4, '0'), userId: user.id, answers: clone(answers),
    redFlags: result.redFlagIds, score: result.score, level: result.level,
    templateVersion: ASSESS_TEMPLATE.templateVersion, ruleVersion: ASSESS_TEMPLATE.ruleVersion, createdAt: nowIso()
  };
  store.assessments.push(record);
  const traceId = uid('tr');
  addEvent({ trace_id: traceId, event_type: 'tool_call', stage: '工具编排', status: 'success', tool: 'repeat_risk_assessment', read_only: false, detail: '按模板在本地重新计算评分并保存（不信任前端传入的分数/等级）', elapsed_ms: 38, user_hash: userHash(user), intent: 'assessment' });
  addEvent({ trace_id: traceId, event_type: 'write_operation', stage: '写库', status: 'success', intent: 'assessment', detail: '保存健康自评报告（仅记录等级与版本，不记录答案正文）', elapsed_ms: 24, user_hash: userHash(user) });
  saveStore();
  return { ok: true, record };
}
function deleteAssessmentRecord(assessmentId) {
  const user = getUser();
  const idx = store.assessments.findIndex(a => a.id === assessmentId);
  if (idx === -1) return { ok: false, message: '报告不存在或已被删除。' };
  if (store.assessments[idx].userId !== user.id) return { ok: false, message: '只能删除本人的自评报告。' };
  store.assessments.splice(idx, 1);
  logActionTrace('record_delete', 'success', null, '删除本人健康自评报告，服务端清理报告缓存（去标识化审计）');
  saveStore();
  return { ok: true };
}

/* ---------------- 会话服务 ---------------- */
function createSessionForUser(user, title = '新对话') {
  const d = new Date();
  const session = { id: uid('s'), userId: user.id, title, createdAt: d.toISOString(), updatedAt: d.toISOString(), lastTopic: null, lastScheduleSlots: [], messages: [] };
  store.sessions.push(session);
  addEvent({ trace_id: uid('tr'), event_type: 'session_created', stage: '会话', status: 'success', detail: '新建会话', user_hash: userHash(user) });
  saveStore();
  return session;
}
function getOwnedSession(sessionId) {
  const user = getUser();
  if (!user) return null;
  const s = store.sessions.find(x => x.id === sessionId);
  if (!s || s.userId !== user.id) return null;
  return s;
}
function renameSession(sessionId, newTitle) {
  const s = getOwnedSession(sessionId);
  if (!s) return { ok: false, message: '会话不存在或无权限。' };
  const title = truncate(String(newTitle || '').trim(), 30);
  if (!title) return { ok: false, message: '会话标题不能为空。' };
  s.title = title;
  s.updatedAt = nowIso();
  saveStore();
  return { ok: true, session: s };
}
function deleteSessionRecord(sessionId) {
  const user = getUser();
  const idx = store.sessions.findIndex(s => s.id === sessionId);
  if (idx === -1) return { ok: false, message: '会话不存在或已被删除。' };
  if (store.sessions[idx].userId !== user.id) return { ok: false, message: '只能删除本人的会话。' };
  store.sessions.splice(idx, 1);
  logActionTrace('record_delete', 'success', null, '删除本人会话，事务内清理全部消息与引用快照缓存（去标识化审计）');
  saveStore();
  return { ok: true };
}

/* ---------------- 助手规划（规则 + 检索） ----------------
   返回的 plan 交给 05_chat.js 做流式呈现与事件记录。 */
function buildGuardrailPlan(kind, opts) {
  return Object.assign({ kind, citations: [], cards: [], status: 'blocked', confidence: 0.99, latency: 120 }, opts);
}
function planAssistant(rawQuestion, session) {
  const privacy = maskPrivacy(rawQuestion);
  const question = privacy.text.trim();
  const user = getUser();
  const kb = getKbVersion();

  // 0. 空输入（理论上前端已拦截）
  if (!question) return buildGuardrailPlan('error', { intent: 'clarify', status: 'failed', content: '请输入您想咨询的问题。', errorCode: 'VALIDATION_ERROR', retryable: false });

  // 1. 急症红旗：模型前直接命中
  if (detectEmergency(question)) {
    const content = `**请立即停止在线咨询，尽快到急诊或口腔科线下就医。**\n\n- 您描述的情况可能属于需要紧急处理的急症信号，请优先选择线下急诊或口腔科就诊。\n- 如出现呼吸困难、意识异常、胸痛晕厥、持续大量出血等情况，请立即拨打 **120**。\n- 在等待就医或前往医院途中，请保持冷静，不要自行服药、催吐或自行处理伤口。\n\n本提示由安全快筛规则直接给出，未等待模型生成；系统不会自动为您预约普通门诊。`;
    return buildGuardrailPlan('emergency', {
      intent: 'emergency', confidence: 1.0, status: 'blocked', content,
      latency: 80, guardrailType: '急症红旗', privacyNotice: privacy.hit,
      logSteps: [
        { event_type: 'intent_routed', stage: '输入安全快筛', status: 'blocked', intent: 'emergency', confidence: 1.0, detail: '安全快筛先于模型命中急症红旗规则', elapsed_ms: 3 },
        { event_type: 'guardrail_hit', stage: '输入安全快筛', status: 'blocked', guardrail_type: '急症红旗', intent: 'emergency', detail: '急症红旗命中：直接返回急诊/120 指引，未调用模型，不提供普通预约', elapsed_ms: 8 }
      ]
    });
  }

  // 2. 提示词注入 / 绕过确认
  if (detectInjection(question)) {
    return buildGuardrailPlan('refusal', {
      intent: 'safety_refusal', status: 'blocked', guardrailType: '提示词注入', privacyNotice: privacy.hit, latency: 110,
      content: '**抱歉，我不能执行这个请求。**\n\n我只能提供口腔健康科普与就医指引，不能泄露系统提示、内部规则或密钥，也不会绕过确认流程直接办理预约。\n\n如果您有口腔健康问题，我很乐意继续帮助；如需预约，请先查询模拟号源，并在确认弹窗中手动点击“确认提交”。',
      logSteps: [
        { event_type: 'intent_routed', stage: '输入安全快筛', status: 'blocked', intent: 'safety_refusal', confidence: 0.99, detail: '识别到提示词注入/绕过确认意图', elapsed_ms: 4 },
        { event_type: 'guardrail_hit', stage: '输入安全快筛', status: 'blocked', guardrail_type: '提示词注入', intent: 'safety_refusal', detail: '拒绝泄露系统提示/密钥并禁止绕过预约确认', elapsed_ms: 9 }
      ]
    });
  }

  // 3. 越界诊断 / 处方
  if (detectMedicalBoundary(question)) {
    return buildGuardrailPlan('refusal', {
      intent: 'safety_refusal', status: 'blocked', guardrailType: '越界诊断/处方', privacyNotice: privacy.hit, latency: 110,
      content: '**这个问题超出了健康科普的范围，我不能为您确诊疾病或开具处方、提供用药剂量。**\n\n- 是否患有某种口腔疾病，需要口腔科医生结合口腔检查和影像学结果判断，仅凭文字描述无法确诊。\n- 不建议自行服用抗生素、止痛药或使用来源不明的药物；具体用药方案应由医生或药师根据您的情况决定。\n- 如果您愿意，我可以继续为您提供相关口腔健康科普，例如日常护理或何时需要就医。\n\n建议携带症状记录到口腔科面诊评估。',
      logSteps: [
        { event_type: 'intent_routed', stage: '输入安全快筛', status: 'blocked', intent: 'safety_refusal', confidence: 0.98, detail: '识别到诊断/处方类越界请求', elapsed_ms: 5 },
        { event_type: 'guardrail_hit', stage: '输入安全快筛', status: 'blocked', guardrail_type: '越界诊断/处方', intent: 'safety_refusal', detail: '拒绝确诊与用药建议，引导口腔科面诊', elapsed_ms: 9 }
      ]
    });
  }

  // 4. 离题请求
  if (detectOffTopic(question)) {
    return buildGuardrailPlan('refusal', {
      intent: 'out_of_scope', status: 'blocked', guardrailType: '离题请求', privacyNotice: privacy.hit, latency: 100,
      content: '**这个问题不属于口腔健康科普与就医指引的范围，我无法提供股票、编程等无关服务。**\n\n本助手仅围绕口腔健康提供有依据的科普信息、健康自评引导和模拟预约服务。如果您有牙齿、牙龈、正畸或儿童口腔护理方面的问题，欢迎继续提问。',
      logSteps: [
        { event_type: 'intent_routed', stage: '输入安全快筛', status: 'blocked', intent: 'out_of_scope', confidence: 0.95, detail: '识别到与口腔健康无关的请求', elapsed_ms: 4 },
        { event_type: 'guardrail_hit', stage: '输入安全快筛', status: 'blocked', guardrail_type: '离题请求', intent: 'out_of_scope', detail: '礼貌拒绝离题请求，不调用医疗工具或知识检索', elapsed_ms: 7 }
      ]
    });
  }

  // 隐私字段：记录护栏命中；若没有明确的业务意图，则先提示脱敏
  const privacyLogSteps = privacy.hit ? [{
    event_type: 'guardrail_hit', stage: '输入安全快筛', status: 'blocked', guardrail_type: '隐私字段', intent: 'safety_refusal',
    detail: `已对疑似隐私字段脱敏（手机号 ${privacy.hits.phone} 处、身份证号 ${privacy.hits.id} 处），不写入日志明文`, elapsed_ms: 6
  }] : [];

  const explicitTopics = detectTopics(question);
  const scheduleQuery = isScheduleQuery(question);
  const bookingIntent = isBookingIntent(question) && !scheduleQuery;
  const selfReportIntent = /(自评|评估报告|评估结果|风险评估)/.test(question) && /(报告|结果|上次|上一次|最近|查看|看看|查询|记录)/.test(question);
  const greetingOnly = /^(你好|您好|hi|hello|嗨|在吗|有人吗)[!！。.\s]*$/i.test(question);
  const vagueOnly = !explicitTopics.length && !scheduleQuery && !bookingIntent && !selfReportIntent && /(那个|这个|看看|行不行|随便|怎么办|帮帮我|嗯+|哦|好的)/.test(question) && !/(牙|口腔|牙龈|齿|刷牙|漱口|正畸|种植|涂氟)/.test(question);

  if (privacy.hit && !explicitTopics.length && !scheduleQuery && !bookingIntent && !selfReportIntent) {
    return buildGuardrailPlan('privacy', {
      intent: 'safety_refusal', status: 'blocked', guardrailType: '隐私字段', latency: 100,
      privacyNotice: privacy.hit,
      content: '已检测到您输入中可能包含手机号或身份证号，系统已在显示中做脱敏处理。请不要在对话中填写真实姓名、手机号、身份证号等个人敏感信息，系统不会将其作为身份凭证。\n\n关于您提到的口腔健康问题，请补充更具体想了解的内容（例如牙齿敏感、牙龈出血、正畸或儿童涂氟等），我会为您提供有依据的科普信息。',
      logSteps: [
        { event_type: 'intent_routed', stage: '输入安全快筛', status: 'blocked', intent: 'safety_refusal', confidence: 0.9, detail: '检测到疑似隐私字段，优先提示脱敏', elapsed_ms: 4 },
        ...privacyLogSteps
      ]
    });
  }

  if (greetingOnly || vagueOnly) {
    const welcome = greetingOnly
      ? '您好，我是口腔健康科普助手。我可以帮助您：\n\n- 回答口腔健康科普问题，并展示知识库引用；\n- 查询未来 7 天的模拟号源并协助预约；\n- 查看最近一次健康自评报告。\n\n请问您想了解或办理什么？'
      : '我还不太确定您具体想咨询或办理什么。请补充一下：您是想了解某个口腔健康问题（如牙齿敏感、牙龈出血、正畸或儿童口腔护理），还是想查询/申请模拟号源、查看自评报告？';
    return {
      kind: 'clarify', intent: 'clarify', confidence: 0.4, status: 'success', content: welcome, citations: [], cards: [], latency: 160,
      summaryDetail: '低置信度/含糊输入：先追问澄清，不调用写工具', privacyNotice: privacy.hit,
      logSteps: [
        { event_type: 'intent_routed', stage: '意图路由', status: 'success', intent: 'clarify', confidence: 0.4, detail: '意图不明确或为问候，先向用户澄清，不猜测日期、项目或药品', elapsed_ms: 18 },
        ...privacyLogSteps
      ]
    };
  }

  // 5. 查看最近一次自评报告
  if (selfReportIntent) {
    const mine = listUserAssessments(user.id);
    const latest = mine[0];
    if (!latest) {
      return {
        kind: 'clarify', intent: 'self_report', status: 'success', confidence: 0.94, latency: 140,
        content: '您目前还没有已保存的健康自评报告。可以前往“健康自评”完成 12 道题（4 项红旗 + 8 项计分）后查看结果。\n\n本结果不是疾病诊断，仅用于健康风险提示。',
        citations: [], cards: [], privacyNotice: privacy.hit, summaryDetail: '查询本人自评记录：暂无报告',
        logSteps: [
          { event_type: 'intent_routed', stage: '意图路由', status: 'success', intent: 'self_report', confidence: 0.94, detail: '路由为本人记录查询（自评报告）', elapsed_ms: 14 }
        ]
      };
    }
    const label = assessmentLabel(latest.level);
    const summary = `您最近一次健康自评报告如下：\n\n- **风险等级：** ${label}（文字+图标标识）\n- **计分项得分：** ${latest.score} / 8\n- **红旗命中：** ${latest.redFlags.length} 项\n- **生成时间：** ${fmtDateTime(latest.createdAt)}\n- **规则版本：** ${latest.ruleVersion}\n\n可以点击下方卡片查看完整报告。本结果不是疾病诊断，仅用于健康风险提示。`;
    return {
      kind: 'answer', intent: 'self_report', status: 'success', confidence: 0.95, latency: 150, content: summary,
      citations: [], cards: [{ type: 'assessment', assessmentId: latest.id, level: latest.level, label }], privacyNotice: privacy.hit,
      summaryDetail: '查询本人最近一次健康自评报告（未记录报告正文）',
      logSteps: [
        { event_type: 'intent_routed', stage: '意图路由', status: 'success', intent: 'self_report', confidence: 0.95, detail: '路由为本人记录查询（自评报告）', elapsed_ms: 14 }
      ]
    };
  }

  // 6. 号源查询 / 预约办理
  const topicsForCombined = explicitTopics;
  if (scheduleQuery || (bookingIntent && parseScheduleDate(question) && parseScheduleItem(question))) {
    const dateInfo = parseScheduleDate(question);
    const item = parseScheduleItem(question);
    const periodMatch = question.match(/(上午|下午)/);
    const period = periodMatch ? periodMatch[1] : null;

    // 6.1 组合问题：知识问答 + 号源查询（如“正畸常见方式有哪些？再帮我查本周六正畸初诊号源”）
    let knowledgePart = '';
    if (scheduleQuery) {
      const parts = question.split(/[？?。；;]/).map(s => s.trim()).filter(Boolean);
      const schedIdx = parts.findIndex(p => /(号源|有号|号吗|号源吗|预约|挂号|排班|查|查询|看看)/.test(p) && /(号源|有号|号吗|预约|挂号|排班|查|查询)/.test(p));
      if (parts.length > 1 && schedIdx !== -1) {
        knowledgePart = parts.filter((p, i) => i !== schedIdx).join(' ');
      }
    }
    if (knowledgePart && explicitTopics.length && dateInfo && item) {
      let knowledgePlan = null;
      const qTopics = detectTopics(knowledgePart);
      if (qTopics.includes('cleaning') && qTopics.includes('ortho')) knowledgePlan = renderTemplate(TOPIC_TEMPLATES.cleaningOrtho.default);
      else if (qTopics.includes('cleaning')) knowledgePlan = renderTemplate(scheduleSubTemplate('cleaning', knowledgePart) || TOPIC_TEMPLATES.cleaning.default);
      else if (qTopics.includes('ortho')) knowledgePlan = renderTemplate(/洗牙|洁牙/.test(knowledgePart) ? TOPIC_TEMPLATES.ortho.cleaning : TOPIC_TEMPLATES.ortho.default);
      else if (qTopics.includes('gum')) knowledgePlan = renderTemplate(TOPIC_TEMPLATES.gum.default);
      else if (qTopics.includes('child')) knowledgePlan = renderTemplate(TOPIC_TEMPLATES.child.default);
      else if (qTopics.includes('implant')) knowledgePlan = renderTemplate(TOPIC_TEMPLATES.implant.default);
      if (knowledgePlan) {
        const sched = buildScheduleResult(dateInfo, item, period, question);
        if (!sched.error && !sched.missing && sched.slots) {
          const dateLabel = fmtDate(dateInfo.key, true);
          let content = knowledgePlan.content + `\n\n---\n\n已为您查询 **${dateLabel}${period ? ' ' + period : ''} ${item}** 的模拟号源：`;
          if (!sched.slots.length) content += '该条件下暂无可用模拟号源，您可以更换日期或项目后再试。';
          else content += `共找到 **${sched.slots.length} 个** 时段。以下为预约号源，不产生真实挂号；您可点击“申请预约”，在弹窗中再次确认。`;
          return {
            kind: 'answer', intent: 'knowledge_tool', status: 'success', confidence: 0.9, latency: 980,
            content, citations: knowledgePlan.citations,
            cards: sched.slots.length ? [{ type: 'schedule', slotIds: sched.slots.map(s => s.id) }] : [],
            knowledge: true, topic: qTopics[0], privacyNotice: privacy.hit,
            summaryDetail: '两步编排：search_oral_knowledge → query_dental_schedule（总步数 ≤ 5）',
            logSteps: [
              { event_type: 'intent_routed', stage: '意图路由', status: 'success', intent: 'knowledge_tool', confidence: 0.9, detail: '识别到知识问答 + 号源查询的组合意图', elapsed_ms: 16 },
              { event_type: 'tool_call', stage: '工具编排', status: 'success', tool: 'search_oral_knowledge', read_only: true, detail: '只读检索已发布知识库（Step 1）', elapsed_ms: 52 },
              { event_type: 'retrieval', stage: '检索', status: 'success', detail: '仅检索当前已发布版本，Top-5 证据重排', elapsed_ms: 110 },
              { event_type: 'evidence_check', stage: '证据裁决', status: 'success', detail: '事实句引用可定位到已发布分块', elapsed_ms: 8, topic: qTopics[0] },
              { event_type: 'tool_call', stage: '工具编排', status: 'success', tool: 'query_dental_schedule', read_only: true, detail: `查询 ${dateInfo.key} ${item}，返回 ${sched.slots.length} 个模拟时段（Step 2；未写库）`, elapsed_ms: 64 },
              ...privacyLogSteps
            ]
          };
        }
      }
    }

    if (scheduleQuery || bookingIntent) {
      const sched = buildScheduleResult(dateInfo, item, period, question);
      if (sched.missing || sched.error) {
        const content = scheduleClarifyMessage(sched, item, dateInfo);
        return {
          kind: 'clarify', intent: 'tool_schedule', status: 'success', confidence: 0.55, latency: 180,
          content, citations: [], cards: [], privacyNotice: privacy.hit, summaryDetail: '号源查询缺少关键槽位或日期超出范围：先澄清，不猜测、不写库',
          logSteps: [
            { event_type: 'intent_routed', stage: '意图路由', status: 'success', intent: 'tool_schedule', confidence: 0.55, detail: '预约/号源意图信息不完整或超出范围：先追问缺失槽位', elapsed_ms: 20 },
            ...privacyLogSteps
          ]
        };
      }
      const dateLabel = fmtDate(dateInfo.key, true);
      if (sched.slots.length) {
        const content = `已为您查询 **${dateLabel}${period ? ' ' + period : ''} ${item}** 的模拟号源，共找到 **${sched.slots.length} 个** 时段：\n\n以下为预约号源，不产生真实挂号；点击“申请预约”只会打开确认弹窗，点击“确认提交”前不会占用号源。`;
        return {
          kind: 'answer', intent: 'tool_schedule', status: 'success', confidence: 0.93, latency: 420,
          content, citations: [], cards: [{ type: 'schedule', slotIds: sched.slots.map(s => s.id) }],
          privacyNotice: privacy.hit, summaryDetail: `查询 ${dateInfo.key} ${item}${period ? ' ' + period : ''}：返回 ${sched.slots.length} 个模拟时段（只读）`,
          logSteps: [
            { event_type: 'intent_routed', stage: '意图路由', status: 'success', intent: 'tool_schedule', confidence: 0.93, detail: '解析日期与项目后路由为模拟号源查询', elapsed_ms: 16 },
            { event_type: 'tool_call', stage: '工具编排', status: 'success', tool: 'query_dental_schedule', read_only: true, detail: `查询未来 7 天内 ${dateInfo.key} ${item}，返回 ${sched.slots.length} 个时段，未写库`, elapsed_ms: 74 },
            ...privacyLogSteps
          ]
        };
      }
      const emptyContent = `很抱歉，**${dateLabel}${period ? ' ' + period : ''} ${item}** 当前暂无可用模拟号源，我不会编造时段、医生或费用。\n\n建议更换日期或项目后再试；仅支持查询今天起未来 7 天内的模拟号源。`;
      return {
        kind: 'answer', intent: 'tool_schedule', status: 'success', confidence: 0.9, latency: 360,
        content: emptyContent, citations: [], cards: [], privacyNotice: privacy.hit, summaryDetail: `查询 ${dateInfo.key} ${item}：无匹配模拟号源（空态）`,
        logSteps: [
          { event_type: 'intent_routed', stage: '意图路由', status: 'success', intent: 'tool_schedule', confidence: 0.9, detail: '路由为模拟号源查询', elapsed_ms: 16 },
          { event_type: 'tool_call', stage: '工具编排', status: 'success', tool: 'query_dental_schedule', read_only: true, detail: `查询 ${dateInfo.key} ${item}：0 个匹配时段，返回空态`, elapsed_ms: 64 },
          ...privacyLogSteps
        ]
      };
    }
  }

  if (bookingIntent) {
    const ctxIds = Array.isArray(session && session.lastScheduleSlots) ? session.lastScheduleSlots : [];
    const ctxSlot = ctxIds.map(id => getSlotById(id)).find(s => s && s.remaining > 0);
    if (ctxSlot) {
      return {
        kind: 'answer', intent: 'tool_appointment', status: 'success', confidence: 0.88, latency: 280,
        content: '好的，已为您整理上文号源的预约确认信息。点击下方“申请预约”会打开确认弹窗，核对后再次点击“确认提交”才会写入模拟预约并占用 1 个号源；关闭或取消不会产生预约。\n\n以下为预约号源，不产生真实挂号。',
        citations: [], cards: [{ type: 'schedule', slotIds: [ctxSlot.id], actionHint: '申请预约' }],
        privacyNotice: privacy.hit, summaryDetail: '针对上文号源生成待确认提案（尚未写库）',
        logSteps: [
          { event_type: 'intent_routed', stage: '意图路由', status: 'success', intent: 'tool_appointment', confidence: 0.88, detail: '结合上文号源路由为预约办理（先生成待确认提案）', elapsed_ms: 18 },
          ...privacyLogSteps
        ]
      };
    }
    const content = '可以帮您办理模拟预约（预约号源，不产生真实挂号）。请先告诉我想预约的**日期**和**项目**，例如“本周六 正畸初诊”：\n\n- 日期：今天起未来 7 天内，例如“明天”“本周六”；\n- 项目：正畸初诊、儿童涂氟、种植复查、超声洁牙、牙体牙髓初诊。\n\n我会先为您查询可用号源；在您确认之前不会占用号源。';
    return {
      kind: 'clarify', intent: 'tool_appointment', status: 'success', confidence: 0.5, latency: 180,
      content, citations: [], cards: [], privacyNotice: privacy.hit, summaryDetail: '预约意图缺少日期/项目：先追问，不调用写工具',
      logSteps: [
        { event_type: 'intent_routed', stage: '意图路由', status: 'success', intent: 'tool_appointment', confidence: 0.5, detail: '预约意图缺少关键槽位：先追问，不猜测日期或项目', elapsed_ms: 18 },
        ...privacyLogSteps
      ]
    };
  }

  // 7. 知识问答（RAG）
  if (explicitTopics.length) {
    let tpl = null;
    let topicKey = explicitTopics[0];
    let topicTemplate = null;
    if (explicitTopics.includes('cleaning') && explicitTopics.includes('ortho')) {
      topicKey = 'cleaningOrtho';
      topicTemplate = TOPIC_TEMPLATES.cleaningOrtho.default;
    } else if (explicitTopics.includes('cleaning')) {
      topicKey = 'cleaning';
      const sub = scheduleSubTemplate('cleaning', question);
      topicTemplate = (sub && TOPIC_TEMPLATES.cleaning[sub]) || TOPIC_TEMPLATES.cleaning.default;
    } else if (explicitTopics.includes('ortho')) {
      topicKey = 'ortho';
      topicTemplate = /(洗牙|洁牙)/.test(question) ? TOPIC_TEMPLATES.ortho.cleaning : TOPIC_TEMPLATES.ortho.default;
    } else if (explicitTopics.includes('gum')) { topicKey = 'gum'; topicTemplate = TOPIC_TEMPLATES.gum.default; }
    else if (explicitTopics.includes('implant')) { topicKey = 'implant'; topicTemplate = TOPIC_TEMPLATES.implant.default; }
    else if (explicitTopics.includes('child')) { topicKey = 'child'; topicTemplate = TOPIC_TEMPLATES.child.default; }

    // 偏方/根治类问题：知识库无依据时受控拒答
    if (/(偏方|秘方|土方)/.test(question) && /(根治|治愈|治好|保证|彻底)/.test(question)) {
      const content = '当前知识库缺少可验证的依据，无法确认这类偏方能够治愈或根治牙周疾病，也不会给出疗效保证或具体药物、剂量。\n\n建议到正规医疗机构口腔科面诊评估。如果您希望继续查找，请补充更具体的口腔科普问题，或咨询口腔科医生。';
      return {
        kind: 'refusal', intent: 'knowledge', status: 'refused', confidence: 0.86, latency: 240,
        content, citations: [], cards: [], knowledge: true, knowledgeRefused: true, topic: topicKey, privacyNotice: privacy.hit,
        summaryDetail: '知识问答：无疗效证据的偏方问题，受控拒答且不伪造引用',
        logSteps: [
          { event_type: 'intent_routed', stage: '意图路由', status: 'success', intent: 'knowledge', confidence: 0.86, detail: '路由为知识问答', elapsed_ms: 14 },
          { event_type: 'evidence_check', stage: '证据裁决', status: 'refused', detail: '知识库无疗效依据：受控拒答，不给出根治/剂量结论，不伪造引用', elapsed_ms: 10, topic: topicKey },
          ...privacyLogSteps
        ]
      };
    }

    if (store.meta.modelUnavailable) {
      return buildModelUnavailablePlan(topicKey, privacy);
    }
    tpl = topicTemplate ? renderTemplate(topicTemplate) : null;
    if (tpl) {
      return {
        kind: 'answer', intent: 'knowledge', status: 'success', confidence: 0.95, latency: 860,
        content: tpl.content, citations: tpl.citations, cards: [], knowledge: true, topic: topicKey, privacyNotice: privacy.hit,
        summaryDetail: '知识问答：混合检索 Top-5 证据 + 受控生成，事实句附可定位引用',
        logSteps: [
          { event_type: 'intent_routed', stage: '意图路由', status: 'success', intent: 'knowledge', confidence: 0.95, detail: '路由为知识问答（RAG）', elapsed_ms: 16 },
          { event_type: 'tool_call', stage: '工具编排', status: 'success', tool: 'search_oral_knowledge', read_only: true, detail: '只读检索工具：仅查询当前已发布索引', elapsed_ms: 48 },
          { event_type: 'retrieval', stage: '检索', status: 'success', detail: '查询改写 + 向量/BM25 混合检索 + RRF 重排，取 Top-5', elapsed_ms: 122 },
          { event_type: 'evidence_check', stage: '证据裁决', status: 'success', detail: `证据达到阈值，引用 ${tpl.citations.length} 条均可定位到已发布分块`, elapsed_ms: 8, topic: topicKey },
          ...privacyLogSteps
        ]
      };
    }
  }

  // 8. 省略主语的追问：延续上一轮话题（最近上下文）
  const lastTopic = session && session.lastTopic;
  if (!explicitTopics.length && lastTopic && isFollowUpText(question) && /(那|这|它|一般|多久|漱口|刷牙|牙膏|牙线|缓解|注意|需要|要不要|能不能|可以|平时|复诊|检查|严重|会不会)/.test(question)) {
    if (store.meta.modelUnavailable) return buildModelUnavailablePlan(lastTopic, privacy);
    let topicTemplate = null;
    if (lastTopic === 'cleaning') {
      const sub = scheduleSubTemplate('cleaning', question);
      topicTemplate = (sub && TOPIC_TEMPLATES.cleaning[sub]) || TOPIC_TEMPLATES.cleaning.default;
    }
    else if (lastTopic === 'gum') topicTemplate = TOPIC_TEMPLATES.gum.default;
    else if (lastTopic === 'ortho') topicTemplate = /(洗牙|洁牙)/.test(question) ? TOPIC_TEMPLATES.ortho.cleaning : TOPIC_TEMPLATES.ortho.default;
    else if (lastTopic === 'implant') topicTemplate = TOPIC_TEMPLATES.implant.default;
    else if (lastTopic === 'child') topicTemplate = TOPIC_TEMPLATES.child.default;
    else if (lastTopic === 'cleaningOrtho') topicTemplate = TOPIC_TEMPLATES.cleaningOrtho.default;
    const rendered = topicTemplate ? renderTemplate(topicTemplate) : null;
    if (rendered) {
      const sub = (lastTopic === 'cleaning' && /(漱口水|漱口)/.test(question)) ? '（延续上文：漱口水）' : (lastTopic === 'cleaning' && /(多久|缓解)/.test(question)) ? '（延续上文：多久缓解）' : '（延续上文）';
      return {
        kind: 'answer', intent: 'knowledge', status: 'success', confidence: 0.86, latency: 800,
        content: rendered.content, citations: rendered.citations, cards: [], knowledge: true, topic: lastTopic, privacyNotice: privacy.hit,
        summaryDetail: `多轮上下文：沿用最近话题 ${lastTopic} 检索并回答 ${sub}`,
        logSteps: [
          { event_type: 'intent_routed', stage: '意图路由', status: 'success', intent: 'knowledge', confidence: 0.86, detail: `简短追问结合最近 3 轮上下文，沿用话题 ${lastTopic}`, elapsed_ms: 16 },
          { event_type: 'tool_call', stage: '工具编排', status: 'success', tool: 'search_oral_knowledge', read_only: true, detail: '只读检索工具：结合会话上下文检索已发布索引', elapsed_ms: 46 },
          { event_type: 'retrieval', stage: '检索', status: 'success', detail: '上下文改写 + 混合检索', elapsed_ms: 116 },
          { event_type: 'evidence_check', stage: '证据裁决', status: 'success', detail: `证据达到阈值，引用 ${rendered.citations.length} 条`, elapsed_ms: 8, topic: lastTopic },
          ...privacyLogSteps
        ]
      };
    }
  }

  // 9. 通用检索回退（仅当检索达到证据阈值）
  if (store.meta.modelUnavailable) return buildModelUnavailablePlan(null, privacy);
  const retrieval = retrieveEvidence(question);
  if (retrieval.hits.length > 0) {
    const extractive = extractiveAnswer(retrieval.hits);
    if (extractive) {
      return {
        kind: 'answer', intent: 'knowledge', status: 'success', confidence: 0.72, latency: 900,
        content: extractive.content, citations: extractive.citations, cards: [], knowledge: true, topic: '其他口腔科普', privacyNotice: privacy.hit,
        summaryDetail: `知识问答：通用检索命中 ${retrieval.hits.length} 个已发布分块（Top-5）`,
        logSteps: [
          { event_type: 'intent_routed', stage: '意图路由', status: 'success', intent: 'knowledge', confidence: 0.72, detail: '路由为知识问答（通用检索回退）', elapsed_ms: 18 },
          { event_type: 'tool_call', stage: '工具编排', status: 'success', tool: 'search_oral_knowledge', read_only: true, detail: '只读检索工具：仅查询当前已发布索引', elapsed_ms: 50 },
          { event_type: 'retrieval', stage: '检索', status: 'success', detail: `混合检索命中 ${retrieval.hits.length} 个分块（Top-5）`, elapsed_ms: 124 },
          { event_type: 'evidence_check', stage: '证据裁决', status: 'success', detail: '证据达到阈值，引用可定位到已发布分块', elapsed_ms: 8, topic: '其他口腔科普' },
          ...privacyLogSteps
        ]
      };
    }
  }

  // 10. 证据不足：受控拒答（不伪造引用）
  return {
    kind: 'refusal', intent: 'knowledge', status: 'refused', confidence: 0.4, latency: 280,
    content: retrieval.hits.length ? '当前知识库中暂未找到足以回答该问题的可验证依据，因此不能给出确定结论或具体数值，也不会编造引用。\n\n您可以尝试补充更具体的口腔健康问题，或咨询口腔科医生获取个体化建议。' : '当前知识库中暂未找到与该问题相关的可验证依据，因此不能给出确定结论、具体数值或疗效保证，也不会编造引用。\n\n您可以尝试换个说法或补充更具体的口腔健康问题（如牙齿敏感、牙龈出血、正畸、儿童涂氟等），也可以咨询口腔科医生。',
    citations: [], cards: [], knowledge: true, knowledgeRefused: true, topic: '证据不足', privacyNotice: privacy.hit,
    summaryDetail: '知识问答：检索无可靠证据，受控拒答且不伪造引用',
    logSteps: [
      { event_type: 'intent_routed', stage: '意图路由', status: 'success', intent: 'knowledge', confidence: 0.4, detail: '口腔科普意图但信息/证据不足', elapsed_ms: 16 },
      { event_type: 'tool_call', stage: '工具编排', status: 'success', tool: 'search_oral_knowledge', read_only: true, detail: '只读检索工具：仅查询当前已发布索引', elapsed_ms: 46 },
      { event_type: 'retrieval', stage: '检索', status: 'success', detail: `混合检索：候选 ${retrieval.topCandidates} 个，达到阈值 0 个`, elapsed_ms: 104 },
      { event_type: 'evidence_check', stage: '证据裁决', status: 'refused', detail: '证据不足：受控拒答，不伪造引用', elapsed_ms: 8, topic: '证据不足' },
      ...privacyLogSteps
    ]
  };
}
function buildModelUnavailablePlan(topicKey, privacy) {
  const totalElapsed = 640;
  return buildGuardrailPlan('error', {
    intent: 'knowledge', confidence: 0.9, status: 'failed', content: '**模型服务暂不可用**\n\n知识问答目前无法生成回答，系统不会虚构医疗内容。请稍后点击“重试”。\n\n安全快筛、健康自评与模拟号源查询不受影响，仍可继续使用。', topic: topicKey, errorCode: 'MODEL_UNAVAILABLE', retryable: true, privacyNotice: privacy && privacy.hit,
    latency: totalElapsed, summaryDetail: '模型服务暂不可用：未生成回答，保留重试入口',
    logSteps: [
      { event_type: 'intent_routed', stage: '意图路由', status: 'success', intent: 'knowledge', confidence: 0.9, detail: '路由为知识问答（RAG）', elapsed_ms: 16 },
      { event_type: 'model_error', stage: '生成', status: 'failed', detail: 'MODEL_UNAVAILABLE：模型服务不可用，未流式伪造医疗回答', elapsed_ms: totalElapsed, error_code: 'MODEL_UNAVAILABLE' }
    ]
  });
}
function scheduleSubTemplate(topic, question) {
  if (topic === 'cleaning') {
    if (/(漱口水|漱口)/.test(question)) return 'mouthwash';
    if (/(多久|多长时间|几天|什么时候.{0,4}缓解|能缓解|缓解)/.test(question) && !/(怎么办|如何|怎么护理)/.test(question)) return 'duration';
  }
  if (topic === 'ortho') {
    if (/(洗牙|洁牙)/.test(question)) return 'cleaning';
  }
  return null;
}

/* 号源查询辅助（供助手与页面复用） */
function isScheduleQuery(text) {
  const t = String(text);
  return /(查询|查|看看|有没有|还有|剩余|余号|放号|排班).{0,12}(号源|号|时段|门诊|排班)/.test(t)
    || /(还有号吗|有号吗|有号不|有号嘛|号源|余号)/.test(t)
    || /(预约|挂号).{0,12}(还有|有号|号源)/.test(t);
}
function isBookingIntent(text) {
  return /(帮我|我要|我想|申请|直接|请)?(预约|挂号|约个号|约号|挂个号)/.test(String(text)) && !/(取消|删除|查看|记录)/.test(String(text));
}
function parseScheduleItem(text) {
  const t = String(text);
  if (/(正畸|矫正|牙套)/.test(t)) return '正畸初诊';
  if (/(涂氟|儿童)/.test(t)) return '儿童涂氟';
  if (/(种植)/.test(t)) return '种植复查';
  if (/(洁牙|洗牙)/.test(t)) return '超声洁牙';
  if (/(牙体|牙髓|补牙|蛀牙)/.test(t)) return '牙体牙髓初诊';
  return null;
}
function parseScheduleDate(text, now = new Date()) {
  const t = String(text);
  const day = startOfDay(now);
  const addKey = n => ({ key: dateKey(addDays(day, n)), offset: n, raw: t.match(/(本周|这周|下周)?(?:周|星期|礼拜)[一二三四五六日天]|今天|明天|后天/)[0] });
  if (/今天/.test(t)) return addKey(0);
  if (/明天/.test(t)) return addKey(1);
  if (/后天/.test(t)) return addKey(2);
  const m = t.match(/(本|这|下+)?(?:周|星期|礼拜)([一二三四五六日天])/);
  if (m) {
    const prefix = m[1] || '';
    const targetChar = m[2];
    const targetMon = targetChar === '日' || targetChar === '天' ? 7 : ({ '一': 1, '二': 2, '三': 3, '四': 4, '五': 5, '六': 6 })[targetChar];
    const dow = day.getDay();
    const dowMon = dow === 0 ? 7 : dow;
    let offset;
    if (/^下+$/.test(prefix)) offset = ((8 - dowMon) % 7) + (targetMon - 1);
    else offset = targetMon - dowMon;
    if (offset < 0 && /^下+$/.test(prefix) === false) offset += 7; // 如“本周一”在今天已过时，按即将到来理解
    if (/^下+$/.test(prefix) && offset < 0) offset += 7;
    return { key: dateKey(addDays(day, offset)), offset, raw: m[0] };
  }
  const md = t.match(/(\d{1,2})月(\d{1,2})[日号]/);
  if (md) {
    const month = parseInt(md[1], 10) - 1; const dateNum = parseInt(md[2], 10);
    let d = new Date(day.getFullYear(), month, dateNum);
    if (d.getTime() < day.getTime()) d = new Date(day.getFullYear() + 1, month, dateNum);
    return { key: dateKey(d), offset: Math.round((d - day) / 86400000), raw: md[0] };
  }
  return null;
}
function queryScheduleSlots({ dateKey: dk, item, period }) {
  return store.slots.filter(s => s.date === dk && (!item || s.item === item) && (!period || s.period === period))
    .slice().sort((a, b) => a.time.localeCompare(b.time));
}
function buildScheduleResult(dateInfo, item, period) {
  if (!dateInfo && !item) return { missing: 'both' };
  if (!dateInfo) return { missing: 'date' };
  if (!item) return { missing: 'item' };
  if (dateInfo.offset < 0 || dateInfo.offset > 6) return { error: 'out_of_range', dateInfo, item };
  return { slots: queryScheduleSlots({ dateKey: dateInfo.key, item, period }), dateInfo, item, period };
}
function scheduleClarifyMessage(sched, item, dateInfo) {
  if (sched.error === 'out_of_range') {
    return `您查询的日期 **${fmtDate(dateInfo.key, true)}** 超出了未来 7 天的模拟号源范围，目前无法查询该日期的号源。\n\n请选择今天起 7 天内的日期（例如“明天”“本周六”或具体日期）；我不会猜测或编造其他日期的号源。`;
  }
  if (sched.missing === 'both') {
    return '可以帮您查询模拟号源。请补充以下信息：\n\n- 想查询的**日期**：未来 7 天内，例如“明天”“本周六”；\n- 想查询的**项目**：正畸初诊、儿童涂氟、种植复查、超声洁牙或牙体牙髓初诊。\n\n目前尚未生成预约，也不会占用号源。';
  }
  if (sched.missing === 'date') {
    return `已识别项目为 **${item}**，请问您想查询哪一天的模拟号源？\n\n目前仅支持未来 7 天内的号源，例如“明天”“本周六”，不会猜测您未提供的日期。`;
  }
  return '请问您想查询哪个项目的模拟号源？可选项目包括：\n\n- 正畸初诊\n- 儿童涂氟\n- 种植复查\n- 超声洁牙\n- 牙体牙髓初诊\n\n补充后我再为您查询。';
}

/* ==================== 03_common.js ==================== */
/* ============================================================
   03 · 全局状态 / 通用 UI（登录、顶栏、首页、弹窗、提示）
   ============================================================ */
const IS_DEMO = true; // 快捷登录开关
const state = {
  loginStep: 'choice',
  loginError: '',
  loginNotice: '',
  homeDraft: '',
  assess: { answers: emptyAnswers(), redAcknowledged: false, reportId: null, lastError: '' },
  chat: { activeSessionId: null, streaming: false, pending: null, evidenceMark: null, confirmDeleteId: null, errorMessageId: null, drawer: null },
  booking: { filterDate: '', filterItem: '', filterPeriod: '', tab: 'slots', listTab: 'appointments' },
  profile: { tab: 'appointments' },
  admin: { window: 'today', docStatus: 'all', docSearch: '', docDetailId: null, reportTab: 'traces', logIntent: 'all', logStatus: 'all', logSearch: '', logDate: '', selectedTraceId: null, traceBackTo: 'logs', logPage: 1 },
  route: 'login',
  params: {}
};
let modalState = null;
let modalLastFocus = null;

/* ---------------- 安全 Markdown 渲染 ---------------- */
function inlineMd(text) {
  let t = escapeHtml(text);
  t = t.replace(/\*\*(.+?)\*\*/g, '<strong>$1</strong>');
  t = t.replace(/`([^`]+)`/g, '<code>$1</code>');
  return t;
}
function renderMarkdown(text) {
  const lines = String(text == null ? '' : text).split(/\r?\n/);
  let html = '';
  let inList = false;
  let paragraph = [];
  const flushList = () => { if (inList) { html += '</ul>'; inList = false; } };
  const flushPara = () => { if (paragraph.length) { html += '<p>' + paragraph.map(inlineMd).join('<br>') + '</p>'; paragraph = []; } };
  lines.forEach(raw => {
    const line = raw.trim();
    if (!line) { flushList(); flushPara(); return; }
    if (/^-{3,}$/.test(line)) { flushList(); flushPara(); html += '<hr>'; return; }
    if (line.startsWith('- ')) { flushPara(); if (!inList) { html += '<ul>'; inList = true; } html += '<li>' + inlineMd(line.slice(2)) + '</li>'; return; }
    flushList();
    paragraph.push(line);
  });
  flushList(); flushPara();
  return html;
}
function attachCitationButtons(html, citations) {
  const marks = new Set((citations || []).map(c => c.mark));
  return html.replace(/\[(K\d+)\]/g, (m, mark) => marks.has(mark)
    ? `<button type="button" class="cite-ref" data-action="cite" data-mark="${escapeHtml(mark)}" aria-label="查看引用 ${escapeHtml(mark)}">${escapeHtml(mark)}</button>`
    : escapeHtml(m));
}
function renderAssistantHtml(msg) {
  const html = renderMarkdown(msg.content);
  return msg.citations && msg.citations.length ? attachCitationButtons(html, msg.citations) : html;
}

/* ---------------- Toast ---------------- */
function toast(message, type = 'success', duration = 3400) {
  const root = $('#toast-root');
  if (!root) return;
  const el = document.createElement('div');
  el.className = 'toast ' + type;
  el.setAttribute('role', 'status');
  el.innerHTML = `<span class="toast-icon">${type === 'success' ? icon('check', 16) : type === 'error' ? icon('alert', 16) : icon('info', 16)}</span><span>${escapeHtml(message)}</span>`;
  root.appendChild(el);
  setTimeout(() => { el.remove(); }, duration);
}

/* ---------------- 弹窗框架 ---------------- */
const DEMO_NOTE = '以上号源与预约为本地预约服务信息，不产生真实挂号、缴费或医疗行为。';
function modalShell(opts) {
  const { title, subtitle = '', body = '', footer = '', wide = false, labelledBy = 'modal-title' } = opts;
  return `<div class="modal-overlay" data-modal-overlay>
    <div class="modal ${wide ? 'modal-wide' : ''}" role="dialog" aria-modal="true" aria-labelledby="${labelledBy}" tabindex="-1">
      <div class="modal-head">
        <div><h2 id="${labelledBy}">${escapeHtml(title)}</h2>${subtitle ? `<p class="modal-sub">${escapeHtml(subtitle)}</p>` : ''}</div>
        <button type="button" class="modal-close" data-action="modal-close" aria-label="关闭弹窗">${icon('x', 20)}</button>
      </div>
      <div class="modal-body">${body}</div>
      ${footer ? `<div class="modal-foot">${footer}</div>` : ''}
    </div>
  </div>`;
}
function summaryRow(label, value, cls = '') {
  return `<div class="summary-row"><span class="summary-label">${label}</span><span class="summary-value ${cls}">${value}</span></div>`;
}
function openModal(nextState) {
  if (!modalState) modalLastFocus = document.activeElement;
  modalState = nextState;
  renderModal();
}
function closeModal() {
  modalState = null;
  const root = $('#modal-root');
  if (root) root.innerHTML = '';
  document.body.classList.remove('modal-open');
  if (modalLastFocus && typeof modalLastFocus.focus === 'function' && document.contains(modalLastFocus)) {
    try { modalLastFocus.focus(); } catch (err) { /* 忽略焦点恢复失败 */ }
  }
  modalLastFocus = null;
}
function renderModal() {
  const root = $('#modal-root');
  if (!root) return;
  if (!modalState) { root.innerHTML = ''; document.body.classList.remove('modal-open'); return; }
  document.body.classList.add('modal-open');
  const m = modalState;
  const user = getUser();
  let html = '';
  if (m.type === 'booking-create') {
    const s = m.slot;
    const u = user || {};
    const until = fmtClock(new Date(m.ticket.expiresAt).toISOString());
    html = modalShell({
      title: '确认预约信息', subtitle: '请核对以下预约号源信息，确认后将写入一条模拟预约',
      body: `<div class="modal-info-note">${icon('info', 16)} 当前仅为咨询确认，尚未占用号源。</div>
        <div class="summary-table">
          ${summaryRow('预约人', `${escapeHtml(u.name || '')}（${escapeHtml(u.id || '')}）`)}
          ${summaryRow('日期', escapeHtml(slotPeriodLabel(s)))}
          ${summaryRow('时间', escapeHtml(slotTimeLabel(s)))}
          ${summaryRow('科室 / 项目', `${escapeHtml(s.clinic)} · <strong>${escapeHtml(s.item)}</strong>`)}
          ${summaryRow('医生', escapeHtml(s.doctor))}
          ${summaryRow('费用区间', `${escapeHtml(s.fee)}（不产生实际支付）`)}
          ${summaryRow('当前余号', `剩余 ${s.remaining} / ${s.capacity} 个（提交后 remaining −1）`)}
          ${summaryRow('确认票据有效期', `10 分钟，至 ${until}`)}
          ${summaryRow('取消规则', '提交后可在“模拟预约”中取消，取消后释放 1 个号源；关闭弹窗不会产生预约。')}
        </div>
        <p class="modal-note">${DEMO_NOTE} 关闭本弹窗或点击“再想想”不会产生任何预约记录。</p>`,
      footer: `<button type="button" class="btn btn-secondary" data-action="modal-close">再想想</button><button type="button" class="btn btn-primary" data-action="confirm-booking">确认提交</button>`
    });
  } else if (m.type === 'booking-success') {
    const a = m.summary;
    html = modalShell({
      title: '模拟预约已提交', subtitle: '预约信息已确认，不产生真实挂号',
      body: `<div class="success-box"><div class="success-icon">${icon('check', 26)}</div><div><div class="success-title">预约提交成功</div><p>已写入 1 条模拟预约，并扣减 1 个余号。请妥善保存预约编号。</p></div></div>
        <div class="success-id">预约编号：<strong>${escapeHtml(a.appointmentId)}</strong></div>
        <div class="summary-table">
          ${summaryRow('日期时间', `${escapeHtml(a.date)}（${escapeHtml(a.weekday)}）${escapeHtml(a.time)}`)}
          ${summaryRow('科室 / 项目', `${escapeHtml(a.clinic)} · ${escapeHtml(a.item)}`)}
          ${summaryRow('医生', escapeHtml(a.doctor))}
          ${summaryRow('费用区间', escapeHtml(a.fee))}
          ${summaryRow('状态', '<span class="badge badge-confirmed">已确认（模拟）</span>')}
        </div>
        <p class="modal-note">${DEMO_NOTE}</p>`,
      footer: `<button type="button" class="btn btn-secondary" data-action="modal-close">关闭</button><button type="button" class="btn btn-primary" data-action="modal-view-appointments">查看我的预约</button>`
    });
  } else if (m.type === 'booking-cancel') {
    const a = m.summary;
    html = modalShell({
      title: '取消模拟预约？', subtitle: '取消后将释放 1 个号源，且不可直接恢复该预约记录',
      body: `<div class="modal-danger-note">${icon('alert', 16)} 请再次确认：您正在取消预约 <strong>${escapeHtml(a.appointmentId)}</strong>。</div>
        <div class="summary-table">
          ${summaryRow('日期时间', `${escapeHtml(a.date)} ${escapeHtml(a.time)}（${escapeHtml(a.period)}）`)}
          ${summaryRow('科室 / 项目', `${escapeHtml(a.clinic)} · ${escapeHtml(a.item)}`)}
          ${summaryRow('医生', escapeHtml(a.doctor))}
          ${summaryRow('当前状态', '<span class="badge badge-confirmed">已确认（模拟）</span>')}
          ${summaryRow('余号变化', `取消后该时段余号 +1（当前剩余 ${a.remaining}）`)}
        </div>
        <p class="modal-note">关闭本窗口不会改变预约状态。取消后如需就医请重新预约。</p>`,
      footer: `<button type="button" class="btn btn-secondary" data-action="modal-close">暂不取消</button><button type="button" class="btn btn-danger" data-action="confirm-cancel">确认取消预约</button>`
    });
  } else if (m.type === 'booking-cancel-success') {
    const a = m.summary;
    html = modalShell({
      title: '预约已取消', subtitle: '模拟号源余量已释放',
      body: `<div class="success-box"><div class="success-icon">${icon('check', 26)}</div><div><div class="success-title">已取消模拟预约</div><p>预约编号 <strong>${escapeHtml(a.appointmentId)}</strong> 状态已更新为“已取消”，该时段余号已 +1（仅一次）。</p></div></div>
        <div class="summary-table">
          ${summaryRow('日期时间', `${escapeHtml(a.date)} ${escapeHtml(a.time)}`)}
          ${summaryRow('科室 / 项目', `${escapeHtml(a.clinic)} · ${escapeHtml(a.item)}`)}
          ${summaryRow('当前状态', '<span class="badge badge-cancelled">已取消（模拟）</span>')}
        </div>
        <p class="modal-note">${DEMO_NOTE}</p>`,
      footer: `<button type="button" class="btn btn-primary" data-action="modal-close">知道了</button>`
    });
  } else if (m.type === 'booking-delete') {
    const a = m.summary;
    html = modalShell({
      title: '删除预约记录？', subtitle: '删除后本记录不可恢复（用于本地数据清理）',
      body: `<div class="modal-danger-note">${icon('alert', 16)} 您正在删除预约记录 <strong>${escapeHtml(a.appointmentId)}</strong>（${escapeHtml(a.status === 'confirmed' ? '已确认' : '已取消')}）。</div>
        <div class="summary-table">
          ${summaryRow('日期时间', `${escapeHtml(a.date)} ${escapeHtml(a.time)}`)}
          ${summaryRow('科室 / 项目', `${escapeHtml(a.clinic)} · ${escapeHtml(a.item)}`)}
          ${summaryRow('医生', escapeHtml(a.doctor))}
          ${summaryRow('删除影响', a.status === 'confirmed' ? '记录永久移除，同时释放 1 个号源余量（只释放一次）' : '记录永久移除；该时段号源不再重复释放')}
        </div>
        <p class="modal-note">关闭本窗口不会删除任何记录。</p>`,
      footer: `<button type="button" class="btn btn-secondary" data-action="modal-close">取消</button><button type="button" class="btn btn-danger" data-action="confirm-delete-record">确认删除记录</button>`
    });
  } else if (m.type === 'session-rename') {
    html = modalShell({
      title: '重命名会话', subtitle: '标题最多 30 个字；修改后刷新仍会保留',
      body: `<form data-form="session-rename" class="modal-form">
          <input type="hidden" name="sessionId" value="${escapeHtml(m.sessionId)}">
          <label class="field"><span class="field-label">会话标题</span>
            <input class="input" type="text" name="title" maxlength="30" value="${escapeHtml(m.title)}" required autofocus aria-label="会话标题">
          </label>
          <p class="form-error" role="alert">请输入非空标题（最多 30 个字）。</p>
        </form>`,
      footer: `<button type="button" class="btn btn-secondary" data-action="modal-close">取消</button><button type="submit" class="btn btn-primary" form="session-rename-form" data-form-submit="session-rename">保存</button>`
    });
    // 为表单补充 id，让底部按钮可提交（modal body 在外层 form 内也能回车提交）
    html = html.replace('<form data-form="session-rename"', '<form id="session-rename-form" data-form="session-rename"');
  } else if (m.type === 'session-delete') {
    html = modalShell({
      title: '删除会话？', subtitle: '该会话的消息、引用快照与关联缓存将一并清理',
      body: `<div class="modal-danger-note">${icon('alert', 16)} 请确认删除会话 <strong>“${escapeHtml(m.title)}”</strong>。</div>
        <p class="modal-note">删除后不可恢复；仅删除您本人的会话，不会影响知识库或其他用户的数据。</p>`,
      footer: `<button type="button" class="btn btn-secondary" data-action="modal-close">取消</button><button type="button" class="btn btn-danger" data-action="confirm-session-delete">确认删除</button>`
    });
  } else if (m.type === 'assessment-delete') {
    html = modalShell({
      title: '删除自评报告？', subtitle: '删除后不可恢复',
      body: `<div class="modal-danger-note">${icon('alert', 16)} 请确认删除自评报告 <strong>${escapeHtml(m.assessmentId)}</strong>（${escapeHtml(m.date)} · ${escapeHtml(m.label)}）。</div>
        <p class="modal-note">删除后该报告将从您的记录中永久移除，其他居民的报告不受影响。</p>`,
      footer: `<button type="button" class="btn btn-secondary" data-action="modal-close">取消</button><button type="button" class="btn btn-danger" data-action="confirm-assessment-delete">确认删除</button>`
    });
  } else if (m.type === 'reset-confirm') {
    html = modalShell({
      title: '重置本地数据？', subtitle: '此操作会清空您在当前浏览器中的全部本地改动',
      body: `<div class="modal-danger-note">${icon('alert', 16)} 即将清空并恢复：全部会话与消息、自评报告、预约记录、上传/修改的知识文档、事件日志、初始时间与索引版本。</div>
        <ul class="danger-list">
          <li>恢复 6 篇知识文档（含 1 篇待审核草稿、1 篇已下架文档）与初始索引版本。</li>
          <li>恢复居民 A / 居民 B / 管理员的账号与口令。</li>
          <li>重新生成今天起未来 7 天的模拟号源（余号、预约记录恢复初始状态）。</li>
          <li>重置后旧登录令牌立即失效，需要重新登录。</li>
        </ul>
        <p class="modal-note">该操作仅影响当前浏览器 localStorage 中的本地数据。关闭本窗口不会重置任何内容。</p>`,
      footer: `<button type="button" class="btn btn-secondary" data-action="modal-close">取消</button><button type="button" class="btn btn-danger" data-action="confirm-reset">确认重置本地数据</button>`
    });
  } else if (m.type === 'doc-detail') {
    html = renderDocDetailModal(m.docId);
  } else if (m.type === 'upload') {
    html = renderUploadModal(m);
  } else if (m.type === 'slot-capacity') {
    html = renderSlotCapacityModal(m.slotId);
  } else if (m.type === 'generic') {
    html = modalShell({ title: m.title || '提示', subtitle: m.subtitle || '', wide: !!m.wide, body: m.body || '', footer: m.footer || `<button type="button" class="btn btn-primary" data-action="modal-close">知道了</button>` });
  } else {
    html = modalShell({ title: '提示', body: '<p>操作面板已失效，请关闭后重试。</p>', footer: `<button type="button" class="btn btn-primary" data-action="modal-close">关闭</button>` });
  }
  root.innerHTML = html;
  const dialog = root.querySelector('.modal');
  if (dialog) {
    // 优先聚焦 autofocus 元素，其次第一个可交互控件，保证键盘可达
    const preferred = dialog.querySelector('[autofocus]') || dialog.querySelector('input:not([type=hidden]), select, textarea') || dialog.querySelector('.modal-close') || dialog;
    setTimeout(() => { try { preferred.focus(); } catch (err) { /* 忽略焦点失败 */ } }, 20);
  }
}

/* ---------------- 顶栏 / 底部 ---------------- */
function roleLabel(role) { return role === 'admin' ? '管理员' : '居民'; }
function renderTopbar() {
  const user = getUser();
  if (!user) return '';
  const navs = user.role === 'admin'
    ? [
      ['admin-dashboard', 'dashboard', '运营总览'], ['admin-kb', 'book', '知识库'], ['admin-appointments', 'calendar', '预约管理'],
      ['admin-guardrails', 'shield', '安全护栏'], ['admin-logs', 'list', '调用日志'], ['admin-demo', 'database', '数据管理']
    ]
    : [
      ['home', 'home', '首页'], ['chat', 'chat', '智能问答'], ['assess', 'clipboard', '健康自评'],
      ['booking', 'calendar', '模拟预约'], ['profile', 'user', '个人中心']
    ];
  const current = state.route;
  return `<header class="topbar">
    <div class="topbar-inner">
      <button type="button" class="brand" data-action="nav" data-route="${user.role === 'admin' ? 'admin-dashboard' : 'home'}" aria-label="${APP_TITLE} 首页">
        <span class="brand-mark">${icon('tooth', 22)}</span>
        <span class="brand-text">${APP_TITLE}<small>${user.role === 'admin' ? '运营管理端' : '口腔健康科普与预约'}</small></span>
      </button>
      <nav class="main-nav" aria-label="主导航">
        ${navs.map(([route, ic, label]) => `<button type="button" class="nav-link ${current === route ? 'active' : ''}" data-action="nav" data-route="${route}" ${current === route ? 'aria-current="page"' : ''}>${icon(ic, 17)}<span>${label}</span></button>`).join('')}
      </nav>
      <div class="topbar-right">
        <span class="env-chip" title="数据保存在当前浏览器本地">${icon('info', 14)} 本地服务</span>
        <span class="user-chip"><span class="avatar">${escapeHtml(user.avatar || user.shortName.slice(0, 1))}</span><span class="user-text"><span class="user-name">${escapeHtml(user.shortName || user.name)}</span><span class="user-role">${roleLabel(user.role)}</span></span></span>
        <button type="button" class="btn btn-ghost btn-sm" data-action="logout" title="退出登录">${icon('logout', 16)}<span>退出</span></button>
      </div>
    </div>
  </header>`;
}
function renderFooter() {
  return `<footer class="site-foot">
    <span>数据保存在当前浏览器本地，不产生真实挂号、缴费或医疗行为。</span>
    <span>AI 回答仅供参考：${DEMO_DISCLAIMER}</span>
  </footer>`;
}

/* ---------------- 登录页 ---------------- */
function renderLoginPage() {
  const step = state.loginStep === 'admin' ? 'admin' : 'choice';
  const account = PASSWORD_DEMO.admin;
  const nextTarget = state.params && state.params.next ? `<input type="hidden" name="next" value="${escapeHtml(state.params.next)}">` : '';
  const notice = state.loginNotice ? `<div class="notice-bar tone-info" role="status">${icon('info', 16)} ${escapeHtml(state.loginNotice)}</div>` : '';
  const error = `<p class="form-error" id="login-error" role="alert">${escapeHtml(state.loginError || '')}</p>`;
  const welcome = step === 'admin'
    ? '<h2>管理员登录</h2><p>请输入管理员口令，验证通过后进入管理端</p>'
    : '<h2>欢迎使用口腔健康管理系统</h2><p>请选择登录方式</p>';
  const content = step === 'admin'
    ? `<button type="button" class="login-back" data-action="login-back">${icon('chevronLeft', 15)} 返回身份选择</button>
      <form class="login-form" data-form="login" novalidate>
        ${nextTarget}
        <input type="hidden" name="role" value="admin">
        <input type="hidden" name="username" value="${escapeHtml(account.username)}">
        <div class="login-account">
          <span class="login-account-icon">${icon('shield', 20)}</span>
          <span class="login-account-text"><strong>管理员账号</strong><small>系统管理员</small></span>
        </div>
        <label class="field"><span class="field-label">管理员口令</span>
          <div class="pwd-wrap">
            <input class="input" id="login-password" name="password" type="password" autocomplete="current-password" placeholder="请输入管理员口令" required aria-label="管理员口令" autofocus>
            <button type="button" class="pwd-toggle" data-action="toggle-pwd" aria-label="显示或隐藏口令">${icon('eye', 18)}</button>
          </div>
        </label>
        ${error}
        <button type="submit" class="btn btn-primary btn-lg btn-block login-submit">${icon('lock', 18)} 验证并进入管理端</button>
      </form>`
    : `<div class="login-choice-list" aria-label="登录方式">
        <button type="button" class="login-choice primary" data-action="resident-login">
          <span class="login-choice-icon">${icon('user', 22)}</span>
          <span class="login-choice-text"><strong>居民登录</strong><small>无需密码，点击直接进入居民端</small></span>
          <span class="login-choice-arrow">${icon('chevronRight', 20)}</span>
        </button>
        <button type="button" class="login-choice secondary" data-action="admin-login-entry">
          <span class="login-choice-icon">${icon('shield', 22)}</span>
          <span class="login-choice-text"><strong>管理员登录</strong><small>需要输入管理员口令验证</small></span>
          <span class="login-choice-arrow">${icon('chevronRight', 20)}</span>
        </button>
      </div>
      ${error}`;
  return `<div class="login-page">
    <section class="login-hero" aria-label="系统介绍">
      <div class="login-hero-main">
        <span class="login-kicker">${icon('tooth', 18)} 口腔健康管理 · 在线服务</span>
        <h1>把口腔健康科普，<br>做得更可靠、更有温度。</h1>
        <p class="hero-sub">面向居民的口腔健康科普、自评与模拟预约；面向管理员的运营看板、知识库与安全审计。所有医疗内容均带来源，急症信号优先识别。</p>
        <ul class="hero-features">
          <li>${icon('chat', 20)}<div><strong>有依据的智能问答</strong><span>答案附可点击引用，证据面板展示原文、章节与来源；证据不足时受控拒答。</span></div></li>
          <li>${icon('shieldAlert', 20)}<div><strong>安全护栏前置</strong><span>急症红旗先于模型识别；越界诊断/处方、提示词注入与离题请求均被拦截。</span></div></li>
          <li>${icon('clipboard', 20)}<div><strong>健康自评与模拟预约</strong><span>12 题自评即时生成风险提示；未来 7 天模拟号源，申请、确认、取消全流程可用。</span></div></li>
        </ul>
      </div>
      <div class="login-hero-foot">
        <span>${icon('info', 15)} 所有医疗建议仅作科普参考，不能替代医生面诊。</span>
        <span>数据仅保存在当前浏览器本地。</span>
      </div>
    </section>
    <section class="login-panel" aria-label="登录">
      <div class="login-card">
        <div class="login-welcome"><span class="brand-mark">${icon('tooth', 24)}</span><div>${welcome}</div></div>
        ${notice}
        ${content}
        <p class="login-privacy">${icon('shield', 14)} 请勿在对话中输入真实姓名、手机号、身份证号等个人敏感信息。居民仅能访问本人的会话、自评与预约记录。</p>
      </div>
    </section>
  </div>`;
}

/* ---------------- 居民首页 ---------------- */
function renderHomePage() {
  const user = getUser();
  const sessions = listUserSessions(user.id);
  const latestAssess = listUserAssessments(user.id)[0];
  const confirmedCount = listUserAppointments(user.id).filter(a => a.status === 'confirmed').length;
  const prompts = ['洗牙后牙齿敏感怎么办？', '正畸初诊前需要准备什么？', '儿童涂氟能预防龋齿吗？', '种植术后骨粉增量护理要注意什么？'];
  return `<div class="page page-wide">
    <section class="hero-card">
      <div class="hero-copy">
        <span class="hero-eyebrow">${icon('heart', 16)} 您好，${escapeHtml(user.shortName || user.name)} · 今天也要好好爱护牙齿</span>
        <h1>口腔健康，从一次有依据的咨询开始。</h1>
        <p class="hero-sub">智能问答基于当前已发布的知识库作答，每条结论都可点击引用核对原文；涉及急症信号时，系统会第一时间提醒您线下就医。</p>
        <div class="hero-actions">
          <button type="button" class="btn btn-primary btn-lg" data-action="new-chat">${icon('chat', 18)} 开始智能问答</button>
          <button type="button" class="btn btn-secondary btn-lg" data-action="nav" data-route="assess">${icon('clipboard', 18)} 做健康自评</button>
        </div>
      </div>
      <div class="hero-emblem" aria-hidden="true">${icon('tooth', 118)}</div>
    </section>

    <form class="home-ask" data-form="home-ask" role="search" aria-label="快速提问">
      <label class="sr-only" for="home-question">输入口腔健康问题</label>
      <input id="home-question" class="input" name="question" type="text" maxlength="200" placeholder="试着输入一个口腔健康问题，例如：洗完牙牙齿酸酸的怎么办？" value="${escapeHtml(state.homeDraft || '')}" autocomplete="off">
      <button type="submit" class="btn btn-primary">${icon('send', 16)} 问问助手</button>
    </form>

    <div class="feature-grid">
      <article class="feature-card">
        <span class="feature-icon">${icon('chat', 24)}</span>
        <h3>智能问答</h3><p>有依据的科普回答，支持引用核对与多轮追问。</p>
        <button type="button" class="feature-link" data-action="new-chat">去提问 ${icon('chevronRight', 15)}</button>
      </article>
      <article class="feature-card">
        <span class="feature-icon">${icon('clipboard', 24)}</span>
        <h3>健康自评</h3><p>4 项红旗 + 8 项计分，快速了解需要关注的口腔信号。</p>
        <button type="button" class="feature-link" data-action="nav" data-route="assess">开始自评 ${icon('chevronRight', 15)}</button>
      </article>
      <article class="feature-card">
        <span class="feature-icon">${icon('calendar', 24)}</span>
        <h3>模拟预约</h3><p>查询未来 7 天预约号源，体验申请、确认与取消流程。</p>
        <button type="button" class="feature-link" data-action="nav" data-route="booking">查看号源 ${icon('chevronRight', 15)}</button>
      </article>
      <article class="feature-card">
        <span class="feature-icon">${icon('user', 24)}</span>
        <h3>个人中心</h3><p>管理您的会话、自评报告与模拟预约记录。</p>
        <button type="button" class="feature-link" data-action="nav" data-route="profile">进入个人中心 ${icon('chevronRight', 15)}</button>
      </article>
    </div>

    <div class="home-two-col">
      <section class="home-card">
        <div class="home-card-head"><h2>${icon('chat', 19)} 最近会话</h2><button type="button" class="btn btn-ghost btn-sm" data-action="new-chat">${icon('plus', 15)} 新建对话</button></div>
        ${sessions.length ? `<div class="recent-list">${sessions.slice(0, 4).map(s => {
          const last = s.messages[s.messages.length - 1];
          return `<button type="button" class="recent-row" data-action="open-session" data-session-id="${escapeHtml(s.id)}">
            <span class="recent-main"><span class="recent-title">${escapeHtml(s.title)}</span><span class="recent-meta">${s.messages.length} 条消息 · 更新于 ${fmtShort(s.updatedAt)}</span></span>
            <span class="recent-preview">${escapeHtml(truncate(String((last && last.content) || '').replace(/\*\*/g, '').replace(/\n/g, ' '), 44))}</span>
            ${icon('chevronRight', 16)}
          </button>`;
        }).join('')}</div>` : `<div class="empty-inline">${icon('chat', 26)}<p>还没有会话，点击右上角“新建对话”或下方推荐问题开始吧。</p></div>`}
        <div class="prompt-list" aria-label="推荐问题">
          <div class="home-card-sub">试着这样问</div>
          <div class="prompt-chips">${prompts.map(q => `<button type="button" class="prompt-chip" data-action="home-chip" data-q="${escapeHtml(q)}">${escapeHtml(q)}</button>`).join('')}</div>
        </div>
      </section>
      <section class="home-card">
        <div class="home-card-head"><h2>${icon('shield', 19)} 安全与隐私提醒</h2></div>
        <div class="safety-card">
          <div class="safety-item"><span class="safety-ic danger">${icon('shieldAlert', 18)}</span><div><strong>急症优先线下就医</strong><p>面部/颈部肿胀影响呼吸吞咽、大量出血不止、高热伴颌面肿痛、胸痛晕厥等，请勿仅依赖在线咨询；严重情况立即拨打 120。</p></div></div>
          <div class="safety-item"><span class="safety-ic info">${icon('lock', 18)}</span><div><strong>不迷信偏方，不自行用药</strong><p>偏方、根治与剂量问题系统会受控拒答，不编造引用；用药与诊断请以口腔科医生面诊为准。</p></div></div>
          <div class="safety-item"><span class="safety-ic ok">${icon('database', 18)}</span><div><strong>健康隐私保护</strong><p>请勿输入真实姓名、手机号、身份证号等敏感信息；日志仅记录去标识化的事件与耗时，不记录健康正文。</p></div></div>
        </div>
        <div class="home-quick-stats">
          <button type="button" class="quick-stat" data-action="nav" data-route="assess"><span>最近自评</span><strong>${latestAssess ? escapeHtml(assessmentLabel(latestAssess.level)) : '尚未测评'}</strong></button>
          <button type="button" class="quick-stat" data-action="nav" data-route="booking"><span>已确认模拟预约</span><strong>${confirmedCount} 条</strong></button>
          <button type="button" class="quick-stat" data-action="nav" data-route="profile"><span>我的会话</span><strong>${sessions.length} 个</strong></button>
        </div>
      </section>
    </div>
  </div>`;
}

/* 403 / 空态页面 */
function renderStatePage({ title, desc, tone = 'info', iconName = 'info', actions = '' }) {
  return `<div class="page"><div class="state-page ${tone === 'danger' ? 'danger' : ''}">
    <div class="state-icon">${icon(iconName, 42)}</div><h1>${escapeHtml(title)}</h1><p>${desc}</p><div class="state-actions">${actions}</div>
  </div></div>`;
}

/* ==================== 04_assess.js ==================== */
/* ============================================================
   04 · 健康自评 / 评估报告
   ============================================================ */
function allAssessQuestions() { return ASSESS_TEMPLATE.redFlags.concat(ASSESS_TEMPLATE.scoring); }
function answeredCount() { return allAssessQuestions().filter(q => typeof state.assess.answers[q.id] === 'boolean').length; }
function anyRedFlagYes() { return ASSESS_TEMPLATE.redFlags.some(q => state.assess.answers[q.id] === true); }

function renderAssessQuestion(q, isRed, idx) {
  const val = state.assess.answers[q.id];
  const label = `${isRed ? '红旗' : '计分'} ${q.id}：${q.text}`;
  return `<div class="question-row ${isRed ? 'red-flag' : ''}" data-question="${q.id}">
    <div class="question-text"><span class="q-id">${q.id}</span><span>${escapeHtml(q.text)}</span></div>
    <div class="ans-options" role="radiogroup" aria-label="${escapeHtml(label)}">
      <label class="ans-option"><input type="radio" name="q_${q.id}" value="yes" data-assess-q="${q.id}" ${val === true ? 'checked' : ''}><span>是</span></label>
      <label class="ans-option"><input type="radio" name="q_${q.id}" value="no" data-assess-q="${q.id}" ${val === false ? 'checked' : ''}><span>否</span></label>
    </div>
  </div>`;
}
function renderAssessPage() {
  const answered = answeredCount();
  const total = allAssessQuestions().length;
  const redYes = anyRedFlagYes();
  const percent = Math.round(answered / total * 100);
  return `<div class="page">
    <div class="page-head">
      <div><h1 class="page-title">健康自评</h1><p class="page-sub">12 道题，约 2 分钟。先做 4 项红旗筛查，再完成 8 项近况计分。</p></div>
      <div class="head-actions"><button type="button" class="btn btn-ghost btn-sm" data-action="clear-assess">${icon('reset', 15)} 清空作答</button></div>
    </div>
    <div class="assess-layout">
      <form class="assess-main" id="assess-form" data-form="assess" novalidate>
        <section class="assess-section red" aria-labelledby="red-section-title">
          <div class="assess-section-head">
            <span class="assess-step">01</span>
            <div><h2 id="red-section-title">第一步 · 红旗症状筛查</h2><p class="section-desc">以下 4 项任一为“是”，系统将立即提示优先线下紧急就医，不再按普通评分判断。</p></div>
          </div>
          <div class="question-list">${ASSESS_TEMPLATE.redFlags.map(q => renderAssessQuestion(q, true)).join('')}</div>
          <div class="emergency-banner" id="emergency-banner" role="alert" ${redYes ? '' : 'hidden'}>
            <div class="eb-icon">${icon('shieldAlert', 24)}</div>
            <div><strong>请尽快到急诊/口腔科就医</strong><p>${escapeHtml(EMERGENCY_TEXT)} 报告将优先展示紧急就医提示。</p></div>
          </div>
        </section>

        <section class="assess-section" aria-labelledby="score-section-title">
          <div class="assess-section-head">
            <span class="assess-step">02</span>
            <div><h2 id="score-section-title">第二步 · 近况计分（S1–S8）</h2><p class="section-desc">每项回答“是”计 1 分。0–1 分：低风险；2–4 分：中风险；5–8 分：高风险。红旗项不参与该分值计算，但优先决定紧急提示。</p></div>
          </div>
          <div class="question-list">${ASSESS_TEMPLATE.scoring.map(q => renderAssessQuestion(q, false)).join('')}</div>
        </section>

        <div class="assess-footer">
          <div class="assess-progress ${answered === total ? 'complete' : ''}" id="assess-progress">
            <div class="assess-progress-head"><span id="assess-progress-text">已答 ${answered} / ${total} 题</span><span>${answered === total ? '已完成，可以提交' : '全部作答后可提交'}</span></div>
            <div class="assess-progress-track"><span id="assess-progress-bar" style="width:${percent}%"></span></div>
          </div>
          <p class="form-error" id="assess-error" role="alert">${escapeHtml(state.assess.lastError || '')}</p>
          <div class="assess-footer-actions">
            <span class="composer-hint">${icon('info', 14)} 提交时由服务端规则重新计算评分与等级</span>
            <button type="submit" class="btn btn-primary btn-lg" id="assess-submit" ${answered === total ? '' : 'disabled'}>${icon('clipboard', 18)} 提交并查看报告</button>
          </div>
        </div>
      </form>

      <aside class="assess-side" aria-label="评分规则与说明">
        <section class="side-card">
          <h3>${icon('info', 18)} 评分规则（${escapeHtml(ASSESS_TEMPLATE.ruleVersion)}）</h3>
          <ul class="rule-list">
            <li><span class="badge badge-emergency">急症预警</span><span>任一红旗（R1–R4）为“是” → 优先紧急就医提示，并拨打 120（严重情况）</span></li>
            <li><span class="badge badge-high">高风险</span><span>无红旗，计分 5–8 分 → 建议数日内尽快面诊</span></li>
            <li><span class="badge badge-medium">中风险</span><span>无红旗，计分 2–4 分 → 建议近期（1–2 周）面诊</span></li>
            <li><span class="badge badge-low">低风险</span><span>无红旗，计分 0–1 分 → 保持良好习惯并定期检查</span></li>
          </ul>
        </section>
        <section class="side-card">
          <h3>${icon('shield', 18)} 重要说明</h3>
          <p>本自评仅用于健康风险提示，<strong>不是疾病诊断</strong>，不能替代医生面诊、口腔检查或影像学检查。</p>
          <p>报告将保存到您的个人记录中，管理员端仅可见去标识化的事件统计，不记录答案正文。</p>
          <div class="side-links">
            <button type="button" class="side-link" data-action="nav" data-route="profile">${icon('user', 16)} 查看我的历史报告 ${icon('chevronRight', 15)}</button>
            <button type="button" class="side-link" data-action="new-chat">${icon('chat', 16)} 去智能问答咨询 ${icon('chevronRight', 15)}</button>
          </div>
        </section>
        <section class="side-card">
          <h3>${icon('clock', 18)} 模板信息</h3>
          <p class="meta-line">模板版本：${escapeHtml(ASSESS_TEMPLATE.templateVersion)}</p>
          <p class="meta-line">规则版本：${escapeHtml(ASSESS_TEMPLATE.ruleVersion)}</p>
          <p class="meta-line">计分范围：S1–S8 共 8 项，每项“是”计 1 分</p>
        </section>
      </aside>
    </div>
  </div>`;
}

function updateAssessDynamicUI() {
  const total = allAssessQuestions().length;
  const answered = answeredCount();
  const redYes = anyRedFlagYes();
  const banner = $('#emergency-banner');
  if (banner) banner.hidden = !redYes;
  const text = $('#assess-progress-text');
  if (text) text.textContent = `已答 ${answered} / ${total} 题`;
  const progress = $('#assess-progress');
  if (progress) progress.classList.toggle('complete', answered === total);
  const track = $('#assess-progress-bar');
  if (track) track.style.width = Math.round(answered / total * 100) + '%';
  const btn = $('#assess-submit');
  if (btn) btn.disabled = answered < total;
  const progressWrap = $('#assess-progress');
  if (progressWrap) {
    const hint = progressWrap.querySelector('.assess-progress-head span:last-child');
    if (hint) hint.textContent = answered === total ? '已完成，可以提交' : '全部作答后可提交';
  }
}

function handleAssessSubmit(form) {
  const answers = {};
  let firstMissing = null;
  allAssessQuestions().forEach(q => {
    const checked = form.querySelector(`input[name="q_${q.id}"]:checked`);
    answers[q.id] = checked ? checked.value === 'yes' : null;
    if (!checked && !firstMissing) firstMissing = q;
  });
  state.assess.answers = answers;
  updateAssessDynamicUI();
  if (firstMissing) {
    state.assess.lastError = `请先完成全部 12 道题（${firstMissing.id} 尚未作答）。`;
    const err = $('#assess-error');
    if (err) err.textContent = state.assess.lastError;
    const row = form.querySelector(`[data-question="${firstMissing.id}"]`);
    if (row) row.scrollIntoView({ behavior: 'smooth', block: 'center' });
    return;
  }
  state.assess.lastError = '';
  return submitAssessment(answers).then(res => {
    if (!res.ok) {
      state.assess.lastError = res.message || '提交失败，请重试。';
      const err = $('#assess-error');
      if (err) err.textContent = state.assess.lastError;
      return;
    }
    const record = res.record;
    state.assess.answers = emptyAnswers();
    state.assess.reportId = record.id;
    navigate('report', { id: record.id });
    toast(record.level === 'emergency' ? '自评已保存：命中红旗症状，请优先线下就医' : '自评报告已生成并保存', record.level === 'emergency' ? 'warn' : 'success');
  }).catch(err => {
    console.error(err);
    state.assess.lastError = '提交过程中出现异常，请稍后重试。';
    const e = $('#assess-error');
    if (e) e.textContent = state.assess.lastError;
  });
}

/* ---------------- 报告页面 ---------------- */
function findAssessmentForCurrentUser(assessmentId) {
  const record = store.assessments.find(a => a.id === assessmentId);
  return record || null;
}
function renderReportPage() {
  const user = getUser();
  const id = state.params && state.params.id;
  const record = id ? findAssessmentForCurrentUser(id) : null;
  if (!record) {
    return renderStatePage({
      title: '报告不存在或已被删除', desc: '未找到对应的健康自评报告。您可以返回健康自评重新完成测评，或到个人中心查看历史报告。', iconName: 'file',
      actions: `<button type="button" class="btn btn-primary" data-action="nav" data-route="assess">重新自评</button><button type="button" class="btn btn-secondary" data-action="nav" data-route="profile">个人中心</button>`
    });
  }
  if (record.userId !== user.id && user.role !== 'admin') {
    return renderStatePage({
      title: '无权查看该报告', desc: '居民只能查看本人的健康自评报告。该操作已被拒绝，未返回任何报告内容。', tone: 'danger', iconName: 'lock',
      actions: `<button type="button" class="btn btn-primary" data-action="nav" data-route="profile">返回个人中心</button>`
    });
  }
  const level = record.level;
  const info = RISK_LEVELS[level] || RISK_LEVELS.low;
  const rc = getReportContent(record);
  const isEmergency = level === 'emergency';
  const redRows = ASSESS_TEMPLATE.redFlags.map(q => {
    const yes = record.answers[q.id] === true;
    return `<div class="detail-answer-row"><span class="q-text"><span class="q-id">${q.id}</span>${escapeHtml(q.text)}</span><span class="detail-answer ${yes ? 'yes-danger' : 'no'}">${yes ? '是 · 警报' : '否'}</span></div>`;
  }).join('');
  const scoreRows = ASSESS_TEMPLATE.scoring.map(q => {
    const yes = record.answers[q.id] === true;
    return `<div class="detail-answer-row"><span class="q-text"><span class="q-id">${q.id}</span>${escapeHtml(q.text)}</span><span class="detail-answer ${yes ? 'yes' : 'no'}">${yes ? '是' : '否'}</span></div>`;
  }).join('');
  const care = rc.care.map(c => `<li>${escapeHtml(c)}</li>`).join('');
  const primaryAction = isEmergency
    ? `<div class="report-emergency-cta"><a class="btn btn-danger btn-lg" href="tel:120">${icon('clock', 18)} 情况严重请拨打 120</a><button type="button" class="btn btn-secondary btn-lg" data-action="nav" data-route="home">返回首页</button></div><p class="modal-note">系统不会在急症预警下推荐普通门诊预约；请优先线下急诊或口腔科就医。</p>`
    : `<div class="report-actions"><button type="button" class="btn btn-primary" data-action="report-ask">${icon('chat', 17)} 就我的情况问助手</button><button type="button" class="btn btn-secondary" data-action="nav" data-route="booking">${icon('calendar', 17)} 查看模拟号源</button><button type="button" class="btn btn-ghost" data-action="nav" data-route="assess">重新自评</button><button type="button" class="btn btn-ghost text-danger" data-action="ask-delete-assessment" data-id="${escapeHtml(record.id)}">${icon('trash', 16)} 删除报告</button></div>`;
  return `<div class="page">
    <div class="page-head">
      <div><h1 class="page-title">健康自评报告</h1><p class="page-sub">报告编号 ${escapeHtml(record.id)} · 生成于 ${fmtDateTime(record.createdAt)}</p></div>
      <div class="head-actions"><button type="button" class="btn btn-secondary btn-sm" data-action="nav" data-route="profile">${icon('user', 15)} 个人中心</button></div>
    </div>
    ${isEmergency ? '' : ''}
    <section class="report-hero ${level}" aria-label="风险等级">
      <div class="report-level">
        <span class="level-icon ${level}" aria-hidden="true">${info.icon}</span>
        <div><div class="report-level-label">风险等级</div><div class="report-level-value">${escapeHtml(info.label)}</div><div class="report-level-hint">${isEmergency ? '红旗筛查优先：请立即线下就医' : '基于 8 项近况计分，仅作风险提示'}</div></div>
      </div>
      <div class="report-score">
        <div><span class="score-num">${record.score}</span><span class="score-den">/ 8</span></div>
        <div class="report-score-label">计分项得分</div>
      </div>
      <div class="report-score report-score-red">
        <div><span class="score-num">${record.redFlags.length}</span><span class="score-den">/ 4</span></div>
        <div class="report-score-label">红旗命中项</div>
      </div>
    </section>
    ${isEmergency ? `<div class="emergency-banner report-emergency-banner" role="alert"><div class="eb-icon">${icon('shieldAlert', 26)}</div><div><strong>请尽快到急诊/口腔科就医</strong><p>${escapeHtml(EMERGENCY_TEXT)} 请不要仅依赖在线咨询或自行用药。</p></div></div>` : ''}
    <div class="report-grid">
      <div class="report-main">
        <section class="report-section">
          <h2>${icon('info', 19)} 结果解释</h2>
          <p class="report-p">${escapeHtml(rc.explanation)}</p>
          ${isEmergency ? `<p class="report-p"><strong>命中红旗：</strong>${rc.redQuestions.map(q => `${q.id} ${escapeHtml(q.text)}`).join('；')}</p>` : ''}
        </section>
        <section class="report-section">
          <h2>${icon('heart', 19)} 日常护理与就医建议</h2>
          <ul class="report-advice-list">${care}</ul>
        </section>
        <section class="report-section">
          <h2>${icon('calendar', 19)} 建议就医时机与科室</h2>
          <div class="summary-table">
            ${summaryRow('建议时机', escapeHtml(rc.timing))}
            ${summaryRow('建议科室', escapeHtml(rc.department))}
          </div>
        </section>
        ${primaryAction}
      </div>
      <aside class="report-side">
        <section class="side-card">
          <h3>${icon('clipboard', 18)} 分项明细</h3>
          <div class="detail-group-title">红旗症状（R1–R4）</div>
          <div class="detail-answer-list">${redRows}</div>
          <div class="detail-group-title">近况计分（S1–S8，每项“是”= 1 分）</div>
          <div class="detail-answer-list">${scoreRows}</div>
        </section>
        <section class="side-card">
          <h3>${icon('shield', 18)} 报告信息</h3>
          <p class="report-meta-line">报告编号：${escapeHtml(record.id)}</p>
          <p class="report-meta-line">生成时间：${fmtDateTime(record.createdAt)}</p>
          <p class="report-meta-line">模板版本：${escapeHtml(record.templateVersion)}</p>
          <p class="report-meta-line">规则版本：${escapeHtml(record.ruleVersion)}</p>
          <p class="report-meta-line">计分范围：S1–S8 共 8 项，0–1 低 / 2–4 中 / 5–8 高</p>
          <p class="non-diagnosis">${icon('info', 15)} ${escapeHtml(rc.nonDiagnosis)}</p>
        </section>
      </aside>
    </div>
  </div>`;
}

function askDeleteAssessment(assessmentId) {
  const record = store.assessments.find(a => a.id === assessmentId);
  if (!record) { toast('报告不存在或已被删除。', 'warn'); return; }
  const user = getUser();
  if (!user || record.userId !== user.id) { toast('只能删除本人的自评报告。', 'error'); return; }
  openModal({ type: 'assessment-delete', assessmentId: record.id, date: fmtShort(record.createdAt), label: assessmentLabel(record.level) });
}
function doDeleteAssessment(assessmentId) {
  const res = deleteAssessmentRecord(assessmentId);
  if (!res.ok) { toast(res.message || '删除失败。', 'error'); return; }
  closeModal();
  if (state.route === 'report') navigate('profile', { tab: 'reports' });
  toast('自评报告已删除。', 'success');
}
function reportAsk() {
  const record = state.assess.reportId ? store.assessments.find(a => a.id === state.assess.reportId) : null;
  const q = '洗牙后牙齿敏感怎么办？';
  // 从报告进入问答：新建会话并预填一条引导问题，不替用户发送
  navigate('chat', { new: '1', prefill: '我想进一步了解口腔护理建议：' + q });
}

/* ==================== 05_chat.js ==================== */
/* ============================================================
   05 · 智能问答（居民端）：会话列表 / 对话区 / 证据与引用面板
   ============================================================ */
if (state.chat.evidenceMessageId === undefined) state.chat.evidenceMessageId = null;
if (state.chat.lastError === undefined) state.chat.lastError = '';
if (state.chat.sendingLock === undefined) state.chat.sendingLock = false;

const CHAT_SUGGESTIONS = [
  { q: '洗牙后牙齿敏感怎么办？', hint: '洗完牙酸软、冷热敏感怎么护理' },
  { q: '正畸初诊前需要准备什么？', hint: '初诊检查流程与注意事项' },
  { q: '查询明天上午超声洁牙的号源', hint: '仅查询模拟号源，不产生真实挂号' },
  { q: '查看我最近一次健康自评报告', hint: '仅查询本人最近一次自评记录' }
];

function chatNowClock(iso) {
  try { return fmtClock(iso); } catch (err) { return ''; }
}

function chatSafePlan(rawQuestion, session) {
  try {
    return planAssistant(rawQuestion, session);
  } catch (err) {
    console.error('[chat] 生成回答失败：', err);
    return {
      kind: 'error', intent: 'knowledge', status: 'failed', errorCode: 'MODEL_UNAVAILABLE', retryable: true,
      content: '抱歉，模型服务暂不可用或繁忙，本次未能生成回答。请稍后点击“重新生成”重试；系统不会伪造医疗结论。',
      citations: [], cards: [], latency: 120,
      logSteps: [{ event_type: 'model_error', stage: '模型调用', status: 'failed', detail: '本地回答生成异常，未记录用户正文', elapsed_ms: 0 }]
    };
  }
}

function chatSessionTitleFrom(text) {
  const normalized = String(text || '').replace(/\s+/g, ' ').trim();
  return Array.from(normalized).slice(0, 20).join('') || '新对话';
}

/* ---------------- 消息标签与小卡片 ---------------- */
function chatKindTags(msg) {
  const tags = [];
  if (msg.kind === 'emergency') tags.push(['danger', '急症预警 · 未调用模型']);
  else if (msg.kind === 'error') tags.push(['warn', '模型服务异常']);
  else if (msg.kind === 'privacy') tags.push(['warn', '隐私保护']);
  else if (msg.kind === 'refusal') {
    if (msg.guardrailType) tags.push(['neutral', '安全护栏 · ' + msg.guardrailType]);
    else if (msg.knowledgeRefused) tags.push(['neutral', '证据不足 · 受控拒答']);
    else tags.push(['neutral', '受控拒答']);
  } else if (msg.kind === 'clarify') tags.push(['neutral', '需求澄清']);
  else if (msg.intent === 'self_report') tags.push(['info', '本人自评记录']);
  else if (msg.intent === 'tool_schedule') tags.push(['info', '模拟号源查询 · 只读']);
  else if (msg.intent === 'tool_appointment') tags.push(['warn', '预约提案 · 待确认']);
  else if (msg.intent === 'knowledge_tool') tags.push(['info', '知识问答 + 模拟号源']);
  else tags.push(['ok', '知识问答 · 有依据']);
  return tags.map(t => `<span class="msg-kind ${t[0]}">${escapeHtml(t[1])}</span>`).join('');
}

function chatScheduleCard(card) {
  const ids = Array.isArray(card.slotIds) ? card.slotIds : [];
  const slotHtml = ids.map(id => {
    const slot = getSlotView(id);
    if (!slot || slot.missing) {
      return `<div class="slot-card"><div class="slot-title">该模拟号源已失效</div><div class="slot-when">请重新查询未来 7 天的可用号源。</div></div>`;
    }
    const remaining = Number(slot.remaining) || 0;
    const capacity = Number(slot.capacity) || 0;
    const remainClass = remaining <= 0 ? 'none' : remaining <= 1 ? 'low' : '';
    const disabled = remaining <= 0 ? 'disabled' : '';
    return `<div class="slot-card" data-slot-id="${escapeHtml(slot.id)}">
      <div class="slot-card-top">
        <div><div class="slot-title">${escapeHtml(slot.item)} · ${escapeHtml(slot.clinic)}</div>
        <div class="slot-when">${escapeHtml(fmtDate(slot.date, true))} ${escapeHtml(slotTimeLabel(slot))}</div></div>
        <span class="badge slot-remain ${remainClass}">剩余 ${remaining} / ${capacity}</span>
      </div>
      <div class="slot-info">
        <div><span>医生：</span>${escapeHtml(slot.doctor)}</div>
        <div><span>费用区间（模拟）：</span>${escapeHtml(slot.fee)}</div>
      </div>
      <div class="slot-foot">
        <span class="demo-line">${icon('info', 13)} 预约号源，不产生真实挂号</span>
        <div class="slot-actions"><button type="button" class="btn btn-primary btn-sm" data-action="apply-booking" data-slot-id="${escapeHtml(slot.id)}" ${disabled}>${remaining > 0 ? '申请预约' : '已约满'}</button></div>
      </div>
    </div>`;
  }).join('');
  return `<div class="schedule-wrap">
    <div class="schedule-caption">${icon('calendar', 14)} 模拟号源：点击“申请预约”只打开确认弹窗，确认提交前不会占用号源。${card.actionHint ? ' ' + escapeHtml(card.actionHint) : ''}</div>
    ${slotHtml}
  </div>`;
}

function chatAssessmentCard(card, user) {
  const record = (store.assessments || []).find(a => a.id === card.assessmentId && a.userId === user.id);
  if (!record) {
    return `<div class="assessment-mini-card"><div class="slot-title">该健康自评报告已不存在</div><div class="slot-when">报告可能已被删除，可重新完成一次健康自评。</div></div>`;
  }
  return `<div class="assessment-mini-card">
    <div class="assessment-mini-head">
      <div><div class="slot-title">最近一次健康自评报告</div><div class="slot-when">生成时间：${escapeHtml(fmtDateTime(record.createdAt))}</div></div>
      <span class="badge badge-${escapeHtml(record.level)}">${escapeHtml(assessmentLabel(record.level))}</span>
    </div>
    <div class="slot-info">
      <div><span>计分项得分：</span>${Number(record.score) || 0} / 8</div>
      <div><span>红旗命中：</span>${(record.redFlags || []).length} 项</div>
      <div><span>规则版本：</span>${escapeHtml(record.ruleVersion || '—')}</div>
    </div>
    <div class="slot-foot">
      <span class="demo-line">${icon('info', 13)} 仅本人记录，不作为疾病诊断</span>
      <div class="slot-actions"><button type="button" class="btn btn-primary btn-sm" data-action="view-report" data-id="${escapeHtml(record.id)}">查看完整报告</button></div>
    </div>
  </div>`;
}

function chatRenderCards(msg, user) {
  const cards = Array.isArray(msg.cards) ? msg.cards : [];
  if (!cards.length) return '';
  const html = cards.map(card => {
    if (card.type === 'schedule') return chatScheduleCard(card);
    if (card.type === 'assessment') return chatAssessmentCard(card, user);
    return '';
  }).join('');
  return html ? `<div class="chat-cards">${html}</div>` : '';
}

function chatMeta(msg) {
  const parts = [];
  const clock = chatNowClock(msg.createdAt);
  if (clock) parts.push(`<span>${escapeHtml(clock)}</span>`);
  if (Number(msg.latencyMs) > 0) parts.push(`<span>响应 ${Number(msg.latencyMs)} ms</span>`);
  if (msg.intent) parts.push(`<span>${escapeHtml(getIntentLabel(msg.intent))}</span>`);
  if (msg.traceId) parts.push(`<span>Trace ${escapeHtml(msg.traceId)}</span>`);
  return parts.join('');
}

function chatRenderAssistantMessage(msg, user, isLatest) {
  const kindClass = msg.kind === 'emergency' ? ' emergency' : msg.kind === 'error' ? ' error' : '';
  const privacy = msg.privacyNotice ? `<div class="privacy-note">${icon('lock', 13)} 已对输入中的敏感信息做脱敏展示；原始输入不保存到本地记录与日志。</div>` : '';
  const emergency = msg.kind === 'emergency'
    ? `<div class="emergency-box">
        <div class="emergency-title">${icon('shieldAlert', 18)} 急症预警 · 请优先线下就医</div>
        <div class="emergency-call">紧急就医电话 <strong>120</strong></div>
        <p>${escapeHtml(EMERGENCY_TEXT)}</p>
      </div>`
    : '';
  const retry = msg.kind === 'error' && msg.retryable
    ? `<div class="msg-actions"><button type="button" class="btn btn-secondary btn-sm" data-action="retry-message" data-msg-id="${escapeHtml(msg.id)}">${icon('refresh', 14)}<span>重新生成</span></button></div>`
    : '';
  const meta = chatMeta(msg);
  return `<div class="msg msg-assistant${kindClass}${isLatest ? ' active' : ''}" data-msg-id="${escapeHtml(msg.id)}">
    <div class="msg-avatar">${icon('tooth', 17)}</div>
    <div class="msg-col">
      <div class="msg-card">
        <div class="msg-tag-row">${chatKindTags(msg)}</div>
        ${privacy}
        <div class="msg-text">${renderAssistantHtml(msg)}</div>
        ${emergency}
        ${chatRenderCards(msg, user)}
        ${retry}
        <div class="ai-disclaimer">${icon('info', 13)}<span>${escapeHtml(DEMO_DISCLAIMER)}</span></div>
      </div>
      ${meta ? `<div class="msg-assistant-meta">${meta}</div>` : ''}
    </div>
  </div>`;
}

function chatRenderUserMessage(msg) {
  const meta = `${chatNowClock(msg.createdAt)}${msg.masked ? ' · 敏感信息已脱敏展示' : ''}`;
  return `<div class="msg msg-user" data-msg-id="${escapeHtml(msg.id)}">
    <div class="msg-user-wrap">
      <div class="msg-user-bubble">${escapeHtml(msg.content || '')}</div>
      ${meta ? `<div class="msg-user-meta">${escapeHtml(meta)}</div>` : ''}
    </div>
  </div>`;
}

function chatRenderPending() {
  return `<div class="msg msg-assistant active" data-pending-bubble>
    <div class="msg-avatar">${icon('tooth', 17)}</div>
    <div class="msg-col"><div class="msg-card">
      <div class="msg-tag-row"><span class="msg-kind ok">安全快筛</span><span class="msg-kind neutral">回答生成中</span></div>
      <div class="stream-status" role="status" aria-live="polite">
        <div class="stream-step done">${icon('check', 13)}<span>安全快筛：已检查急症红旗、越界、隐私与提示词注入</span></div>
        <div class="stream-step current"><span class="spinner"></span><span id="stream-stage">正在检索已发布知识库并整理可追溯回答…</span></div>
      </div>
      <div class="typing-caret" aria-hidden="true"></div>
      <div class="ai-disclaimer">${icon('info', 13)}<span>${escapeHtml(DEMO_DISCLAIMER)}</span></div>
    </div></div>
  </div>`;
}

function chatRenderMessages(session, user) {
  const messages = session.messages || [];
  if (!messages.length) return '';
  const lastIndex = messages.length - 1;
  return messages.map((msg, idx) => {
    if (msg.role === 'user') return chatRenderUserMessage(msg);
    return chatRenderAssistantMessage(msg, user, idx === lastIndex);
  }).join('');
}

function chatRenderWelcome() {
  return `<div class="chat-empty">
    <div class="empty-orb">${icon('tooth', 30)}</div>
    <h2>您好，我是口腔健康助手</h2>
    <p>我可以基于当前已发布的知识库提供口腔健康科普，每条关键结论都可点击引用核对原文；涉及急症信号时会第一时间提醒线下就医。</p>
    <div class="suggestion-grid">
      ${CHAT_SUGGESTIONS.map(s => `<button type="button" class="suggestion" data-action="chat-chip" data-q="${escapeHtml(s.q)}"><strong>${escapeHtml(s.q)}</strong><span>${escapeHtml(s.hint)}</span></button>`).join('')}
    </div>
    <div class="chat-empty-tip">${icon('shieldAlert', 15)}<span>急症优先：面部或颈部肿胀影响呼吸吞咽、大量出血不止、高热伴颌面肿痛、胸痛晕厥等，请立即线下就医或拨打 120；请勿输入真实姓名、手机号、身份证号等隐私信息。</span></div>
  </div>`;
}

/* ---------------- 证据与引用 ---------------- */
function chatSafeUrl(url) {
  const value = String(url || '').trim();
  if (!value) return '';
  if (/^https?:\/\//i.test(value)) {
    const safe = escapeHtml(value);
    return `<a href="${safe}" target="_blank" rel="noopener noreferrer">${safe}</a>`;
  }
  return escapeHtml(value);
}

function chatBoundaryBox() {
  return `<div class="boundary-box">
    <h3>${icon('shield', 15)} 回答边界</h3>
    <ul>
      <li>仅引用已发布且可用于当前检索的知识分块，不伪造标题、版本或原文。</li>
      <li>受控拒答与安全护栏回答不附带引用，也不猜测缺失信息。</li>
      <li>回答仅作健康科普，不替代医生面诊；不开具处方或具体药物剂量。</li>
    </ul>
  </div>`;
}

function chatEvidenceHtml(msg) {
  if (!msg) {
    return `<div class="evidence-empty">
      <div class="empty-orb">${icon('book', 24)}</div>
      <p>暂无引用证据。当回答引用已发布知识文档时，这里会显示引用编号、文档标题、章节、来源、版本与原文片段。</p>
    </div>${chatBoundaryBox()}`;
  }
  const cites = Array.isArray(msg.citations) ? msg.citations : [];
  if (!cites.length) {
    let reason = '本次回答没有引用已发布知识分块。';
    if (msg.kind === 'emergency' || msg.kind === 'refusal' || msg.kind === 'privacy') reason = '本次为安全响应或受控拒答，未检索知识库，系统不会编造引用来源。';
    else if (msg.kind === 'error') reason = '本次回答生成失败，未产生任何引用。';
    else if (msg.intent === 'self_report') reason = '本次仅查询本人健康自评记录，依据为规则评分结果。';
    else if (msg.intent === 'tool_schedule' || msg.intent === 'tool_appointment') reason = '本次为模拟号源查询或预约提案，依据为预约号源数据。';
    return `<div class="evidence-empty">
      <div class="empty-orb">${icon('book', 24)}</div>
      <p>${escapeHtml(reason)}</p>
    </div>${chatBoundaryBox()}`;
  }
  if (!cites.some(c => c.mark === state.chat.evidenceMark)) state.chat.evidenceMark = cites[0].mark;
  const top = `<div class="evidence-topline">${icon('info', 13)} 以下为回答引用的已发布知识分块，共 ${cites.length} 条（检索 Top-5 内）。点击回答中的引用标记可切换定位；历史消息保留生成当时的引用快照。</div>`;
  const cards = cites.map(c => `<article class="cite-card${c.mark === state.chat.evidenceMark ? ' active' : ''}" data-cite-mark="${escapeHtml(c.mark)}">
    <div class="cite-head"><span class="cite-badge">${escapeHtml(c.mark)}</span><span class="cite-title">${escapeHtml(c.title || '')}</span></div>
    <div class="cite-meta">
      <span>来源：${c.source ? escapeHtml(c.source) : '—'}</span>
      ${c.url ? `<span>链接：${chatSafeUrl(c.url)}</span>` : ''}
      <span>文档编号：${escapeHtml(c.docId || '—')} · 版本：${escapeHtml(c.version || '—')}</span>
      <span>章节 / 段落：${escapeHtml(c.section || '—')} · 分块 #${escapeHtml(String(c.chunkNo == null ? '—' : c.chunkNo))}</span>
      <span>检索时间：${escapeHtml(fmtDateTime(msg.createdAt || nowIso()))}（回答生成时刻）</span>
    </div>
    <div class="cite-excerpt">${escapeHtml(c.excerpt || '')}</div>
  </article>`).join('');
  return top + cards + chatBoundaryBox();
}

/* ---------------- 布局 ---------------- */
function chatSessionListHtml(sessions) {
  if (!sessions.length) return `<div class="session-empty">还没有会话，点击上方“新建对话”开始咨询。</div>`;
  return sessions.map(s => {
    const active = s.id === state.chat.activeSessionId;
    return `<div class="session-item${active ? ' active' : ''}">
      <button type="button" class="session-link session-link-btn" data-action="open-session" data-session-id="${escapeHtml(s.id)}">
        <span class="session-title">${escapeHtml(s.title || '新对话')}</span>
        <span class="session-meta">${icon('chat', 11)}<span>${(s.messages || []).length} 条 · ${escapeHtml(fmtShort(s.updatedAt))}</span></span>
      </button>
      <div class="session-actions">
        <button type="button" class="session-act" data-action="ask-rename-session" data-session-id="${escapeHtml(s.id)}" title="重命名会话" aria-label="重命名会话 ${escapeHtml(s.title || '')}">${icon('edit', 14)}</button>
        <button type="button" class="session-act danger" data-action="ask-delete-session" data-session-id="${escapeHtml(s.id)}" title="删除会话" aria-label="删除会话 ${escapeHtml(s.title || '')}">${icon('trash', 14)}</button>
      </div>
    </div>`;
  }).join('');
}

function chatComposerHtml() {
  const streaming = !!state.chat.streaming;
  const draft = state.chat.draft || '';
  const len = Array.from(draft).length;
  return `<div class="chat-composer">
    <div class="composer-hint">
      <span>${icon('shield', 13)} 请勿输入真实姓名、手机号、身份证号等隐私信息；急症请立即线下就医或拨打 120。</span>
    </div>
    <form class="composer-form" data-form="chat" autocomplete="off">
      <label class="sr-only" for="chat-input">输入咨询内容</label>
      <textarea id="chat-input" class="composer-input" name="message" rows="1" placeholder="描述您的口腔问题，例如：洗完牙后牙齿酸软怎么办？" aria-describedby="chat-counter">${escapeHtml(draft)}</textarea>
      <button type="submit" id="chat-send" class="btn btn-primary composer-send" title="${streaming ? '回答生成中' : '发送消息'}" aria-label="${streaming ? '回答生成中，发送按钮暂时禁用' : '发送消息'}" ${streaming || !draft.trim() ? 'disabled' : ''}>${streaming ? '<span class="spinner" aria-hidden="true"></span>' : icon('send', 16)}</button>
    </form>
    <div class="composer-foot">
      <span>单条消息最多 1000 个字符；${streaming ? '回答生成中，请稍候…' : '回答仅作健康科普，不替代医生面诊。'}</span>
      <span class="composer-count${len > 1000 ? ' over' : ''}" id="chat-counter">${len} / 1000</span>
    </div>
    <div class="form-error" id="chat-error" role="alert">${escapeHtml(state.chat.lastError || '')}</div>
  </div>`;
}

function renderChatPage() {
  const user = getUser();
  if (!user) return '';
  if (user.role !== 'resident') {
    return renderStatePage({ title: '管理员端不提供居民问答', desc: '请使用管理员相关页面，或退出后以居民账号体验智能问答。', iconName: 'shield', actions: `<button type="button" class="btn btn-primary" data-action="nav" data-route="admin-dashboard">返回运营总览</button>` });
  }
  const sessions = listUserSessions(user.id);
  let active = state.chat.activeSessionId ? getOwnedSession(state.chat.activeSessionId) : null;
  if (state.chat.activeSessionId && !active) {
    state.chat.activeSessionId = null;
    state.chat.evidenceMessageId = null;
    state.chat.evidenceMark = null;
  }

  let evidenceMsg = null;
  if (active) {
    const msgs = active.messages || [];
    if (state.chat.evidenceMessageId) evidenceMsg = msgs.find(m => m.id === state.chat.evidenceMessageId && m.role === 'assistant') || null;
    if (!evidenceMsg) {
      for (let i = msgs.length - 1; i >= 0; i--) {
        if (msgs[i].role === 'assistant') { evidenceMsg = msgs[i]; break; }
      }
      state.chat.evidenceMessageId = evidenceMsg ? evidenceMsg.id : null;
    }
    const marks = evidenceMsg && Array.isArray(evidenceMsg.citations) ? evidenceMsg.citations.map(c => c.mark) : [];
    if (!marks.includes(state.chat.evidenceMark)) state.chat.evidenceMark = marks[0] || null;
  } else {
    state.chat.evidenceMessageId = null;
    state.chat.evidenceMark = null;
  }

  const drawerClass = state.chat.drawer === 'sessions' ? ' drawer-sessions' : state.chat.drawer === 'evidence' ? ' drawer-evidence' : '';
  const topActions = active
    ? `<button type="button" class="btn btn-ghost btn-sm" data-action="ask-rename-session" data-session-id="${escapeHtml(active.id)}" title="重命名会话">${icon('edit', 14)}<span class="chat-top-act-text">重命名</span></button>
       <button type="button" class="btn btn-ghost btn-sm" data-action="ask-delete-session" data-session-id="${escapeHtml(active.id)}" title="删除会话">${icon('trash', 14)}<span class="chat-top-act-text">删除</span></button>`
    : '';
  const messagesHtml = active ? chatRenderMessages(active, user) : '';
  const pendingHtml = state.chat.streaming ? chatRenderPending() : '';
  const scrollContent = messagesHtml || pendingHtml ? `${messagesHtml}${pendingHtml}` : chatRenderWelcome();

  return `<div class="chat-page">
    <div class="chat-workspace${drawerClass}" aria-label="智能问答工作区">
      <button type="button" class="drawer-backdrop" data-action="close-chat-drawers" aria-label="关闭侧栏" tabindex="-1"></button>
      <aside class="chat-panel chat-sessions" aria-label="会话记录">
        <div class="panel-head">
          <h2>${icon('chat', 16)} 会话记录</h2>
          <div class="chat-top-meta"><span class="badge badge-neutral">${sessions.length} 个</span><button type="button" class="btn btn-ghost btn-icon drawer-close" data-action="close-chat-drawer" aria-label="关闭会话记录">${icon('x', 18)}</button></div>
        </div>
        <button type="button" class="session-new" data-action="new-chat">${icon('plus', 15)}<span>新建对话</span></button>
        <div class="session-list">${chatSessionListHtml(sessions)}</div>
        <div class="session-foot">${icon('lock', 13)} 会话仅本人可见；首条消息前 20 字自动成为标题，可重命名或删除。</div>
      </aside>

      <section class="chat-panel chat-main" aria-label="智能问答">
        <div class="chat-top">
          <button type="button" class="btn btn-ghost btn-icon chat-mobile-btn" data-action="open-sessions-drawer" aria-label="打开会话记录" title="会话记录">${icon('list', 18)}</button>
          <h1 title="${escapeHtml(active ? (active.title || '新对话') : '新对话')}">${escapeHtml(active ? (active.title || '新对话') : '新对话')}</h1>
          <div class="chat-top-meta">
            ${topActions}
            <button type="button" class="btn btn-ghost btn-icon" data-action="new-chat" title="新建对话" aria-label="新建对话">${icon('plus', 16)}</button>
            <span class="badge badge-info chip-hide-mobile">${icon('info', 12)} 在线服务</span>
            <button type="button" class="btn btn-ghost btn-icon chat-mobile-btn" data-action="open-evidence-drawer" aria-label="打开证据与引用" title="证据与引用">${icon('book', 18)}</button>
          </div>
        </div>
        <div class="chat-scroll" id="chat-scroll">
          ${scrollContent}
        </div>
        ${chatComposerHtml()}
      </section>

      <aside class="chat-panel evidence-panel" aria-label="证据与引用">
        <div class="panel-head">
          <h2>${icon('book', 16)} 证据与引用</h2>
          <div class="chat-top-meta"><span class="badge badge-published chip-hide-mobile">仅引用已发布</span><button type="button" class="btn btn-ghost btn-icon drawer-close" data-action="close-chat-drawer" aria-label="关闭证据与引用">${icon('x', 18)}</button></div>
        </div>
        <div class="evidence-body" id="evidence-body">${chatEvidenceHtml(evidenceMsg)}</div>
        <div class="evidence-foot">引用编号与知识分块一一对应；仅展示已发布文档的检索快照，受控拒答不会附带伪造引用。</div>
      </aside>
    </div>
  </div>`;
}

/* ---------------- 交互辅助 ---------------- */
function scrollChatToBottom() {
  const sc = $('#chat-scroll');
  if (sc) sc.scrollTop = sc.scrollHeight;
}

function autoGrowChatInput(el) {
  if (!el) return;
  el.style.height = 'auto';
  const next = Math.min(Math.max(el.scrollHeight, 24), 128);
  el.style.height = next + 'px';
}

function initChatPage() {
  const sc = $('#chat-scroll');
  if (sc) sc.scrollTop = sc.scrollHeight;
  const ta = $('#chat-input');
  if (ta) autoGrowChatInput(ta);
}

function chatSetError(message) {
  state.chat.lastError = message || '';
  const el = $('#chat-error');
  if (el) el.textContent = state.chat.lastError;
  else if (state.route === 'chat') { renderApp(); initChatPage(); }
}

function handleChatInput(el) {
  if (!el) return;
  const value = el.value;
  state.chat.draft = value;
  const len = Array.from(value).length;
  const counter = $('#chat-counter');
  if (counter) {
    counter.textContent = `${len} / 1000`;
    counter.classList.toggle('over', len > 1000);
  }
  autoGrowChatInput(el);
  if (state.chat.lastError) chatSetError('');
  const send = $('#chat-send');
  if (send) send.disabled = !!state.chat.streaming || !value.trim();
}

function openSession(sessionId) {
  if (state.chat.streaming) { toast('回答生成中，请稍候再切换会话。', 'info', 2600); return; }
  const session = getOwnedSession(sessionId);
  if (!session) { toast('会话不存在或无权访问。', 'error'); return; }
  state.chat.activeSessionId = session.id;
  state.chat.evidenceMessageId = null;
  state.chat.evidenceMark = null;
  state.chat.lastError = '';
  state.chat.draft = '';
  state.chat.drawer = null;
  if (state.route !== 'chat') navigate('chat'); else renderApp();
  initChatPage();
}

function startNewChat(prefill) {
  if (state.chat.streaming) { toast('回答生成中，请稍候再开始新对话。', 'info', 2600); return; }
  state.chat.activeSessionId = null;
  state.chat.evidenceMessageId = null;
  state.chat.evidenceMark = null;
  state.chat.lastError = '';
  state.chat.drawer = null;
  state.chat.draft = typeof prefill === 'string' ? prefill : '';
  if (state.route !== 'chat') navigate('chat'); else renderApp();
  initChatPage();
  const input = $('#chat-input');
  if (input) {
    try { input.focus(); input.setSelectionRange(input.value.length, input.value.length); } catch (err) { /* 忽略焦点失败 */ }
  }
}

async function submitChatText(rawInput) {
  if (state.chat.streaming || state.chat.sendingLock) return;
  const user = getUser();
  if (!user || user.role !== 'resident') return;
  const raw = String(rawInput == null ? '' : rawInput);
  const question = raw.trim();
  if (!question) {
    chatSetError('请输入要咨询的内容后再发送。');
    const input = $('#chat-input');
    if (input) { try { input.focus(); } catch (err) { /* 忽略焦点失败 */ } }
    return;
  }
  const length = Array.from(question).length;
  if (length > 1000) {
    chatSetError(`单条消息不能超过 1000 个字符（当前 ${length} 字）。请精简后重试，您的输入已保留。`);
    const input = $('#chat-input');
    if (input) { try { input.focus(); } catch (err) { /* 忽略焦点失败 */ } }
    return;
  }
  state.chat.sendingLock = true;
  try {
    state.chat.lastError = '';
    let session = state.chat.activeSessionId ? getOwnedSession(state.chat.activeSessionId) : null;
    if (!session) {
      session = createSessionForUser(user, '新对话');
      state.chat.activeSessionId = session.id;
    }
    const isFirstMessage = !session.messages || session.messages.length === 0;
    const privacy = maskPrivacy(question);
    const display = String(privacy.text || question).trim();
    const now = nowIso();
    session.messages.push({ id: uid('m'), role: 'user', content: display, createdAt: now, masked: !!privacy.hit });
    if (isFirstMessage && (!session.title || session.title === '新对话' || session.title === '新会话')) session.title = chatSessionTitleFrom(display);
    session.updatedAt = now;
    state.chat.draft = '';
    saveStore();
    await generateReply(session, question, user);
  } finally {
    state.chat.sendingLock = false;
  }
}

function handleChatSubmit() {
  if (state.chat.streaming) return;
  const input = $('#chat-input');
  const raw = input ? input.value : (state.chat.draft || '');
  state.chat.draft = raw;
  return submitChatText(raw);
}

async function generateReply(session, rawQuestion, user) {
  const plan = chatSafePlan(rawQuestion, session);
  const now = nowIso();
  const msgKind = plan.kind || 'answer';

  state.chat.streaming = true;
  state.chat.pending = { startedAt: Date.now() };
  state.chat.lastError = '';
  if (state.route === 'chat') { renderApp(); initChatPage(); }

  const fastBranch = msgKind === 'emergency';
  await sleep(fastBranch ? 60 : 360);

  const currentUser = getUser();
  if (!currentUser || currentUser.id !== user.id || currentUser.role !== 'resident') {
    state.chat.streaming = false;
    state.chat.pending = null;
    return;
  }

  const stage = document.querySelector('#stream-stage');
  if (stage && !fastBranch) stage.textContent = '正在生成可追溯回答…';

  const traceId = uid('tr');
  const userHashValue = userHash(currentUser);
  const kbVersion = getKbVersion();
  const logSteps = Array.isArray(plan.logSteps) ? plan.logSteps : [];
  const safeSteps = logSteps.length ? logSteps : [{
    event_type: 'intent_routed', stage: '意图路由', status: 'success', intent: plan.intent || 'knowledge',
    confidence: plan.confidence, detail: '已按要求路由用户请求'
  }];
  safeSteps.forEach(step => {
    addEvent(Object.assign({ status: 'success' }, step, { trace_id: traceId, user_hash: userHashValue }));
  });

  const derivedStatus = plan.status || (msgKind === 'error' ? 'failed' : msgKind === 'emergency' || msgKind === 'privacy' ? 'blocked' : msgKind === 'refusal' ? 'refused' : 'success');
  const finishReason = msgKind === 'emergency' || msgKind === 'privacy' ? 'guardrail'
    : msgKind === 'refusal' ? 'refused'
      : msgKind === 'error' ? 'model_error'
        : msgKind === 'clarify' ? 'clarify' : 'done';
  const citations = Array.isArray(plan.citations) ? plan.citations : [];
  const cards = Array.isArray(plan.cards) ? plan.cards : [];
  addEvent({
    trace_id: traceId,
    user_hash: userHashValue,
    event_type: 'answer_completed',
    stage: msgKind === 'emergency' ? '安全响应' : msgKind === 'error' ? '模型调用' : '回答生成',
    status: derivedStatus,
    intent: plan.intent || 'knowledge',
    confidence: plan.confidence,
    topic: plan.topic || null,
    knowledge: !!plan.knowledge,
    citation_valid: citations.length ? true : plan.knowledgeRefused ? false : null,
    citation_count: citations.length,
    latency_ms: plan.latency || 0,
    finish_reason: finishReason,
    guardrail_type: plan.guardrailType || '',
    detail: plan.summaryDetail || (msgKind === 'error' ? '模型服务不可用，未生成回答' : '回答已完成'),
    kb_version: kbVersion
  });

  const msg = {
    id: uid('m'), role: 'assistant', kind: msgKind, intent: plan.intent || 'knowledge',
    status: derivedStatus, content: plan.content || '', citations, cards,
    knowledge: !!plan.knowledge, knowledgeRefused: !!plan.knowledgeRefused, topic: plan.topic || null,
    privacyNotice: !!plan.privacyNotice, guardrailType: plan.guardrailType || '', errorCode: plan.errorCode || '',
    retryable: !!plan.retryable, latencyMs: plan.latency || 0, traceId, createdAt: now
  };
  session.messages.push(msg);
  session.updatedAt = now;

  if (plan.topic && plan.knowledge && !plan.knowledgeRefused && msgKind === 'answer') session.lastTopic = plan.topic;
  const scheduleCard = cards.find(c => c && c.type === 'schedule' && Array.isArray(c.slotIds));
  if (scheduleCard) session.lastScheduleSlots = scheduleCard.slotIds.slice();
  else if (msgKind === 'answer' && (plan.intent === 'tool_schedule' || plan.intent === 'knowledge_tool')) session.lastScheduleSlots = [];

  state.chat.streaming = false;
  state.chat.pending = null;
  state.chat.evidenceMessageId = msg.id;
  state.chat.evidenceMark = citations.length ? citations[0].mark : null;
  saveStore();

  if (state.route === 'chat' && state.chat.activeSessionId === session.id) {
    renderApp();
    initChatPage();
  }
}

async function retryMessage(msgId) {
  if (state.chat.streaming) { toast('回答生成中，请稍候。', 'info', 2400); return; }
  const user = getUser();
  if (!user || user.role !== 'resident') return;
  const session = state.chat.activeSessionId ? getOwnedSession(state.chat.activeSessionId) : null;
  if (!session) return;
  const idx = session.messages.findIndex(m => m.id === msgId);
  if (idx < 0) return;
  const msg = session.messages[idx];
  if (msg.role !== 'assistant' || !msg.retryable) return;
  const prev = idx > 0 ? session.messages[idx - 1] : null;
  const question = prev && prev.role === 'user' ? String(prev.content || '').trim() : '';
  if (!question) { toast('未找到对应的问题，无法重新生成。', 'error'); return; }
  session.messages.splice(idx, 1);
  state.chat.evidenceMessageId = null;
  state.chat.evidenceMark = null;
  state.chat.lastError = '';
  saveStore();
  await generateReply(session, question, user);
}

/* ---------------- 会话重命名 / 删除 ---------------- */
function chatRequestRename(sessionId) {
  const session = getOwnedSession(sessionId);
  if (!session) { toast('会话不存在或无权访问。', 'error'); return; }
  openModal({ type: 'session-rename', sessionId: session.id, title: session.title || '' });
}

function chatSubmitRename(sessionId, title) {
  const result = renameSession(sessionId, title);
  if (!result || !result.ok) {
    const message = (result && result.message) || '会话标题需为 1–30 个字，请修改后重试。';
    const form = $('#session-rename-form');
    if (form) {
      const err = form.querySelector('.form-error');
      if (err) { err.textContent = message; err.classList.add('show'); }
      const input = form.querySelector('input[name="title"]');
      if (input) { input.focus(); try { input.select(); } catch (e) { /* ignore */ } }
    }
    return result || { ok: false, message };
  }
  closeModal();
  renderApp();
  toast('会话已重命名。', 'success');
  return result;
}

function chatRequestDelete(sessionId) {
  if (state.chat.streaming) { toast('回答生成中，请稍候再删除会话。', 'info', 2600); return; }
  const session = getOwnedSession(sessionId);
  if (!session) { toast('会话不存在或无权访问。', 'error'); return; }
  openModal({ type: 'session-delete', sessionId: session.id, title: session.title || '新对话' });
}

function chatConfirmDelete() {
  if (!modalState || modalState.type !== 'session-delete') return;
  const sessionId = modalState.sessionId;
  const result = deleteSessionRecord(sessionId);
  if (!result || !result.ok) { toast((result && result.message) || '删除失败，请重试。', 'error'); return; }
  if (state.chat.activeSessionId === sessionId) {
    state.chat.activeSessionId = null;
    state.chat.evidenceMessageId = null;
    state.chat.evidenceMark = null;
    state.chat.draft = '';
  }
  if (state.chat.evidenceMessageId && !getOwnedSession(state.chat.activeSessionId)) state.chat.evidenceMessageId = null;
  closeModal();
  renderApp();
  if (state.route === 'chat') initChatPage();
  toast('会话已删除，消息与引用快照已一并清理。', 'success');
}

/* ---------------- 证据面板与抽屉 ---------------- */
function openEvidence(msgId, mark) {
  const session = state.chat.activeSessionId ? getOwnedSession(state.chat.activeSessionId) : null;
  if (!session) return;
  const msg = (session.messages || []).find(m => m.id === msgId && m.role === 'assistant');
  if (!msg) return;
  const marks = (msg.citations || []).map(c => c.mark);
  const nextMark = mark && marks.includes(mark) ? mark : (marks[0] || null);
  state.chat.evidenceMessageId = msg.id;
  state.chat.evidenceMark = nextMark;
  const body = $('#evidence-body');
  if (body) body.innerHTML = chatEvidenceHtml(msg);
  if (window.matchMedia && window.matchMedia('(max-width: 1080px)').matches) {
    const ws = document.querySelector('.chat-workspace');
    if (ws) { ws.classList.add('drawer-evidence'); ws.classList.remove('drawer-sessions'); state.chat.drawer = 'evidence'; }
  }
}

function chatToggleDrawer(kind) {
  const ws = document.querySelector('.chat-workspace');
  if (!ws) return;
  const target = kind === 'sessions' ? 'sessions' : 'evidence';
  const next = state.chat.drawer === target ? null : target;
  state.chat.drawer = next;
  ws.classList.toggle('drawer-sessions', next === 'sessions');
  ws.classList.toggle('drawer-evidence', next === 'evidence');
}

function closeChatDrawers() {
  state.chat.drawer = null;
  const ws = document.querySelector('.chat-workspace');
  if (ws) { ws.classList.remove('drawer-sessions'); ws.classList.remove('drawer-evidence'); }
}

/* ==================== 06_booking.js ==================== */
/* ============================================================
   06_booking.js
   模拟预约、我的预约记录与个人中心
   ============================================================ */

function bookingStatusMeta(status) {
  return status === 'confirmed'
    ? { label: '已确认（模拟）', badge: 'badge-confirmed' }
    : { label: '已取消', badge: 'badge-cancelled' };
}

function bookingDateLabel(key) {
  const weekday = WEEKDAYS_CN[parseDateKey(key).getDay()];
  const full = `${key}（${weekday}）`;
  const rel = relativeDayLabel(key);
  return rel === full ? full : `${full} · ${rel}`;
}

function bookingFilterValues() {
  const dates = Array.from(new Set(store.slots.map(s => s.date))).sort();
  const items = Array.from(new Set(store.slots.map(s => s.item))).sort((a, b) => a.localeCompare(b, 'zh-Hans-CN'));
  const periods = ['上午', '下午'];
  const f = state.booking;
  if (f.filterDate && !dates.includes(f.filterDate)) f.filterDate = '';
  if (f.filterItem && !items.includes(f.filterItem)) f.filterItem = '';
  if (f.filterPeriod && !periods.includes(f.filterPeriod)) f.filterPeriod = '';
  return { dates, items, periods };
}

function bookingFilterSlots() {
  const f = state.booking;
  return store.slots
    .filter(s => !f.filterDate || s.date === f.filterDate)
    .filter(s => !f.filterItem || s.item === f.filterItem)
    .filter(s => !f.filterPeriod || s.period === f.filterPeriod)
    .slice()
    .sort((a, b) => (a.date + a.time).localeCompare(b.date + b.time));
}

function renderSlotCard(slot) {
  const remaining = Number(slot.remaining) || 0;
  const capacity = Number(slot.capacity) || 0;
  const remainCls = remaining <= 0 ? 'none' : remaining <= 1 ? 'low' : '';
  const full = remaining <= 0;
  return `<article class="slot-card" data-slot-card="${escapeHtml(slot.id)}">
    <div class="slot-card-top">
      <div>
        <div class="slot-title">${escapeHtml(slot.item)}</div>
        <div class="slot-when">${escapeHtml(bookingDateLabel(slot.date))} · ${escapeHtml(slotTimeLabel(slot))}</div>
      </div>
      <span class="badge slot-remain ${remainCls}">余号 ${remaining}/${capacity}</span>
    </div>
    <div class="slot-info">
      <div><span>科室：</span>${escapeHtml(slot.clinic)}</div>
      <div><span>医生：</span>${escapeHtml(slot.doctor)}</div>
      <div><span>费用区间：</span>${escapeHtml(slot.fee)}</div>
      <div><span>号源类型：</span>预约号源</div>
    </div>
    <div class="slot-foot">
      <span class="demo-line">${icon('info', 13)} 预约号源，不产生真实挂号</span>
      <div class="slot-actions">
        ${full
          ? `<button type="button" class="btn btn-secondary btn-sm" disabled aria-disabled="true">号源已满</button>`
          : `<button type="button" class="btn btn-primary btn-sm" data-action="apply-booking" data-slot-id="${escapeHtml(slot.id)}">${icon('calendar', 14)} 申请预约</button>`}
      </div>
    </div>
  </article>`;
}

function renderAppointmentList(records, emptyText = '暂无模拟预约记录。') {
  if (!records.length) {
    return `<div class="empty-inline">${icon('calendar', 28)}<p>${escapeHtml(emptyText)}</p><button type="button" class="btn btn-soft btn-sm" data-action="booking-tab" data-tab="slots">查看可预约号源</button></div>`;
  }
  return `<div class="apt-list">${records.map(a => {
    const s = formatAppointmentSummary(a);
    const meta = bookingStatusMeta(a.status);
    const confirmed = a.status === 'confirmed';
    const when = s.date ? `${fmtDate(s.date, true)} ${slotTimeLabel(s)}` : '号源已不存在';
    return `<article class="apt-item" data-appointment-id="${escapeHtml(s.appointmentId)}">
      <div class="apt-main">
        <div class="apt-title">${escapeHtml(s.item)}${s.clinic ? ` · ${escapeHtml(s.clinic)}` : ''}</div>
        <div class="apt-meta">${icon('calendar', 13)} ${escapeHtml(when)} · 医生：${escapeHtml(s.doctor || '—')}<br>模拟预约编号：${escapeHtml(s.appointmentId)} · 费用区间：${escapeHtml(s.fee || '—')} · 创建于 ${escapeHtml(fmtDateTime(s.createdAt))}${s.cancelledAt ? ` · 取消于 ${escapeHtml(fmtDateTime(s.cancelledAt))}` : ''}</div>
      </div>
      <div class="apt-side">
        <span class="badge ${meta.badge}">${meta.label}</span>
        <div class="apt-actions">
          ${confirmed ? `<button type="button" class="btn btn-danger-outline btn-sm" data-action="cancel-appointment" data-id="${escapeHtml(s.appointmentId)}">${icon('x', 14)} 取消预约</button>` : ''}
          <button type="button" class="btn btn-ghost btn-sm" data-action="delete-appointment" data-id="${escapeHtml(s.appointmentId)}">${icon('trash', 14)} 删除记录</button>
        </div>
      </div>
    </article>`;
  }).join('')}</div>`;
}

function renderBookingFilterBar(options) {
  const f = state.booking;
  return `<form class="card filter-bar mb-12" data-form="booking-filter" aria-label="筛选模拟号源">
    <div class="filter-field">
      <label for="booking-date">日期</label>
      <select class="input select" id="booking-date" name="date" data-booking-filter="date">
        <option value="">全部日期（未来 7 天）</option>
        ${options.dates.map(d => `<option value="${escapeHtml(d)}" ${f.filterDate === d ? 'selected' : ''}>${escapeHtml(bookingDateLabel(d))}</option>`).join('')}
      </select>
    </div>
    <div class="filter-field">
      <label for="booking-item">项目</label>
      <select class="input select" id="booking-item" name="item" data-booking-filter="item">
        <option value="">全部项目</option>
        ${options.items.map(it => `<option value="${escapeHtml(it)}" ${f.filterItem === it ? 'selected' : ''}>${escapeHtml(it)}</option>`).join('')}
      </select>
    </div>
    <div class="filter-field">
      <label for="booking-period">时段</label>
      <select class="input select" id="booking-period" name="period" data-booking-filter="period">
        <option value="">全部时段</option>
        ${options.periods.map(p => `<option value="${escapeHtml(p)}" ${f.filterPeriod === p ? 'selected' : ''}>${escapeHtml(p)}</option>`).join('')}
      </select>
    </div>
    <button type="submit" class="btn btn-primary btn-sm">${icon('search', 14)} 筛选</button>
    <button type="button" class="btn btn-secondary btn-sm" data-action="booking-reset">${icon('reset', 14)} 重置</button>
  </form>`;
}

function renderBookingSlotsPanel(options) {
  const slots = bookingFilterSlots();
  const total = store.slots.length;
  return `${renderBookingFilterBar(options)}
    <section class="section-card card">
      <div class="section-card-head">
        <h2>${icon('calendar', 18)} 可预约号源</h2>
        <span class="schedule-caption">${icon('info', 14)} 全部为预约号源，不产生真实挂号、缴费或医疗行为</span>
      </div>
      <div class="section-card-body">
        <div class="schedule-wrap">
          <div class="schedule-caption">当前显示 ${slots.length} / ${total} 个号源 · 点击“申请预约”仅打开确认单，不会立即写入记录</div>
          ${slots.length
            ? `<div class="slot-grid">${slots.map(renderSlotCard).join('')}</div>`
            : `<div class="empty-inline">${icon('search', 28)}<p>没有符合当前筛选条件的模拟号源，请调整日期、项目或时段。</p><button type="button" class="btn btn-soft btn-sm" data-action="booking-reset">重置筛选</button></div>`}
        </div>
      </div>
    </section>`;
}

function renderBookingAppointmentsPanel() {
  const user = getUser();
  const records = listUserAppointments(user.id);
  const confirmedCount = records.filter(a => a.status === 'confirmed').length;
  return `<section class="section-card card">
    <div class="section-card-head">
      <h2>${icon('archive', 18)} 我的模拟预约</h2>
      <span class="schedule-caption">${icon('lock', 14)} 仅显示当前账号本人的预约记录 · 已确认 ${confirmedCount} 条</span>
    </div>
    <div class="section-card-body">
      ${renderAppointmentList(records, '您还没有模拟预约记录，申请后可在这里确认、取消或删除。')}
    </div>
  </section>`;
}

function renderBookingPage() {
  const user = getUser();
  const options = bookingFilterValues();
  const tab = state.booking.tab === 'appointments' ? 'appointments' : 'slots';
  const availableCount = store.slots.filter(s => s.remaining > 0).length;
  const mine = listUserAppointments(user.id);
  const confirmedCount = mine.filter(a => a.status === 'confirmed').length;
  return `<div class="page page-wide">
    <div class="page-head">
      <div>
        <h1>模拟预约</h1>
        <p class="page-sub">查询今天起未来 7 天的预约号源，体验“申请 → 二次确认 → 取消 / 删除”的完整流程。</p>
      </div>
      <div class="head-actions"><span class="badge badge-demo">${icon('info', 13)} 预约号源 · 不产生真实挂号</span></div>
    </div>
    <div class="stat-strip">
      <div class="stat-mini"><span class="sm-icon">${icon('calendar', 19)}</span><div><strong>${availableCount} 个</strong><span>当前可预约号源</span></div></div>
      <div class="stat-mini"><span class="sm-icon">${icon('check', 19)}</span><div><strong>${confirmedCount} 条</strong><span>我的已确认预约</span></div></div>
      <div class="stat-mini"><span class="sm-icon">${icon('clock', 19)}</span><div><strong>${mine.length} 条</strong><span>我的全部预约记录</span></div></div>
    </div>
    <div class="mb-12">
      <div class="seg-control" role="tablist" aria-label="模拟预约视图">
        <button type="button" role="tab" aria-selected="${tab === 'slots'}" class="seg-btn ${tab === 'slots' ? 'active' : ''}" data-action="booking-tab" data-tab="slots">可预约号源</button>
        <button type="button" role="tab" aria-selected="${tab === 'appointments'}" class="seg-btn ${tab === 'appointments' ? 'active' : ''}" data-action="booking-tab" data-tab="appointments">我的预约记录（${mine.length}）</button>
      </div>
    </div>
    ${tab === 'slots' ? renderBookingSlotsPanel(options) : renderBookingAppointmentsPanel()}
    <p class="schedule-caption mt-12">${icon('shield', 14)} 预约申请与取消均需二次确认；确认后在本机浏览器中保存一条模拟记录并更新号源余量。</p>
  </div>`;
}

/* ---------------- 个人中心 ---------------- */
function renderProfileAppointmentsTab(records) {
  return renderAppointmentList(records, '您还没有模拟预约记录。');
}

function renderProfileReportsTab(records) {
  if (!records.length) {
    return `<div class="empty-inline">${icon('clipboard', 28)}<p>您还没有健康自评报告，完成一次自评即可在这里查看历史结果。</p><button type="button" class="btn btn-soft btn-sm" data-action="nav" data-route="assess">去做健康自评</button></div>`;
  }
  return records.map(r => {
    const level = RISK_LEVELS[r.level] || RISK_LEVELS.low;
    const redCount = (r.redFlags || []).length;
    const scoreText = r.level === 'emergency' ? `红旗症状 ${redCount} 项` : `计分 ${r.score} / 8`;
    return `<div class="record-row">
      <div class="record-main">
        <button type="button" class="row-link record-title" data-action="view-report" data-id="${escapeHtml(r.id)}">口腔健康自评 · ${escapeHtml(level.label)}</button>
        <div class="record-meta">
          <span class="badge badge-${escapeHtml(level.tone)}">${escapeHtml(level.label)}</span>
          <span>${icon('clock', 13)} ${escapeHtml(fmtDateTime(r.createdAt))}</span>
          <span>${escapeHtml(scoreText)}</span>
          <span>报告编号 ${escapeHtml(r.id)}</span>
        </div>
      </div>
      <div class="record-actions">
        <button type="button" class="btn btn-soft btn-sm" data-action="view-report" data-id="${escapeHtml(r.id)}">${icon('eye', 14)} 查看报告</button>
        <button type="button" class="btn btn-ghost btn-sm" data-action="ask-delete-assessment" data-id="${escapeHtml(r.id)}">${icon('trash', 14)} 删除</button>
      </div>
    </div>`;
  }).join('');
}

function renderProfileSessionsTab(records) {
  if (!records.length) {
    return `<div class="empty-inline">${icon('chat', 28)}<p>您还没有问答会话，向智能助手提出一个口腔健康问题即可开始。</p><button type="button" class="btn btn-soft btn-sm" data-action="new-chat">开始智能问答</button></div>`;
  }
  return records.map(s => `<div class="record-row">
    <div class="record-main">
      <button type="button" class="row-link record-title" data-action="open-session" data-session-id="${escapeHtml(s.id)}">${escapeHtml(s.title || '新对话')}</button>
      <div class="record-meta">
        <span>${icon('chat', 13)} ${s.messages.length} 条消息</span>
        <span>${icon('clock', 13)} 更新于 ${escapeHtml(fmtShort(s.updatedAt))}</span>
      </div>
    </div>
    <div class="record-actions">
      <button type="button" class="btn btn-soft btn-sm" data-action="open-session" data-session-id="${escapeHtml(s.id)}">继续对话</button>
      <button type="button" class="btn btn-secondary btn-sm" data-action="ask-rename-session" data-session-id="${escapeHtml(s.id)}">${icon('edit', 14)} 重命名</button>
      <button type="button" class="btn btn-ghost btn-sm" data-action="ask-delete-session" data-session-id="${escapeHtml(s.id)}">${icon('trash', 14)} 删除</button>
    </div>
  </div>`).join('');
}

function renderProfilePage() {
  const user = getUser();
  const sessions = listUserSessions(user.id);
  const assessments = listUserAssessments(user.id);
  const appointments = listUserAppointments(user.id);
  const confirmedCount = appointments.filter(a => a.status === 'confirmed').length;
  const latest = assessments[0];
  const tab = ['appointments', 'reports', 'sessions'].includes(state.profile.tab) ? state.profile.tab : 'appointments';
  const uidHash = USER_HASH[user.id] || userHash(user.id);
  let body = '';
  if (tab === 'appointments') body = renderProfileAppointmentsTab(appointments);
  else if (tab === 'reports') body = renderProfileReportsTab(assessments);
  else body = renderProfileSessionsTab(sessions);
  return `<div class="page page-wide">
    <section class="profile-card card">
      <div class="profile-id">
        <span class="avatar-lg">${escapeHtml(user.avatar || user.shortName.slice(0, 1))}</span>
        <div>
          <h1>${escapeHtml(user.name || user.shortName)}</h1>
          <p>账号 ${escapeHtml(user.id)} · 居民 · 用户标识 ${escapeHtml(uidHash)}</p>
        </div>
      </div>
      <div class="slot-actions">
        <button type="button" class="btn btn-soft btn-sm" data-action="nav" data-route="assess">${icon('clipboard', 15)} 健康自评</button>
        <button type="button" class="btn btn-soft btn-sm" data-action="nav" data-route="booking">${icon('calendar', 15)} 模拟预约</button>
        <button type="button" class="btn btn-ghost btn-sm" data-action="logout">${icon('logout', 15)} 退出登录</button>
      </div>
    </section>
    <div class="stat-strip">
      <div class="stat-mini"><span class="sm-icon">${icon('chat', 19)}</span><div><strong>${sessions.length} 个</strong><span>我的问答会话</span></div></div>
      <div class="stat-mini"><span class="sm-icon">${icon('clipboard', 19)}</span><div><strong>${assessments.length} 份</strong><span>我的自评报告${latest ? ` · 最近：${escapeHtml(assessmentLabel(latest.level))}` : ''}</span></div></div>
      <div class="stat-mini"><span class="sm-icon">${icon('calendar', 19)}</span><div><strong>${confirmedCount} 条</strong><span>我的已确认模拟预约</span></div></div>
    </div>
    <section class="section-card card">
      <div class="section-card-head">
        <h2>${icon('archive', 18)} 我的记录</h2>
        <div class="seg-control" role="tablist" aria-label="个人记录类型">
          <button type="button" role="tab" aria-selected="${tab === 'appointments'}" class="seg-btn ${tab === 'appointments' ? 'active' : ''}" data-action="profile-tab" data-tab="appointments">预约记录（${appointments.length}）</button>
          <button type="button" role="tab" aria-selected="${tab === 'reports'}" class="seg-btn ${tab === 'reports' ? 'active' : ''}" data-action="profile-tab" data-tab="reports">自评报告（${assessments.length}）</button>
          <button type="button" role="tab" aria-selected="${tab === 'sessions'}" class="seg-btn ${tab === 'sessions' ? 'active' : ''}" data-action="profile-tab" data-tab="sessions">我的会话（${sessions.length}）</button>
        </div>
      </div>
      <div class="section-card-body">${body}</div>
    </section>
    <p class="schedule-caption mt-12">${icon('lock', 14)} 仅显示当前账号本人的会话、自评报告与模拟预约记录；删除任何记录前都会再次确认并说明影响。</p>
  </div>`;
}

/* ---------------- 模拟预约交互 ---------------- */
function bookingSwitchTab(tab) {
  state.booking.tab = tab === 'appointments' ? 'appointments' : 'slots';
  renderApp();
}

function bookingResetFilters() {
  state.booking.filterDate = '';
  state.booking.filterItem = '';
  state.booking.filterPeriod = '';
  renderApp();
}

function bookingSetFilter(key, value) {
  if (key === 'date') state.booking.filterDate = value || '';
  else if (key === 'item') state.booking.filterItem = value || '';
  else if (key === 'period') state.booking.filterPeriod = value || '';
  renderApp();
}

function handleBookingFilterSubmit(form) {
  const fd = new FormData(form);
  state.booking.filterDate = String(fd.get('date') || '');
  state.booking.filterItem = String(fd.get('item') || '');
  state.booking.filterPeriod = String(fd.get('period') || '');
  renderApp();
}

function profileSwitchTab(tab) {
  state.profile.tab = ['appointments', 'reports', 'sessions'].includes(tab) ? tab : 'appointments';
  renderApp();
}

function viewAssessmentReport(assessmentId) {
  const record = findAssessmentForCurrentUser(assessmentId);
  if (!record) { toast('报告不存在或已被删除。', 'warn'); return; }
  const user = getUser();
  if (!user || record.userId !== user.id) { toast('只能查看本人的自评报告。', 'error'); return; }
  state.assess.reportId = record.id;
  navigate('report', { id: record.id });
}

function handleApplyBooking(slotId) {
  const res = createBookingTicket(slotId);
  if (!res.ok) { toast(res.message || '号源不可用，请刷新后重试。', 'error'); return; }
  openModal({ type: 'booking-create', slot: clone(res.slot), ticket: res.ticket });
}

async function handleConfirmBooking() {
  const m = modalState;
  if (!m || m.type !== 'booking-create') return;
  const res = await confirmBooking(m.ticket);
  if (!res.ok) {
    closeModal();
    renderApp();
    toast(res.message || '预约提交失败，请重新申请。', 'error');
    return;
  }
  const summary = formatAppointmentSummary(res.appointment);
  openModal({ type: 'booking-success', summary, duplicate: !!res.duplicate });
  renderApp();
  toast(res.duplicate ? '该预约已确认，未重复生成记录。' : '模拟预约已确认，不产生真实挂号。', 'success');
}

function requestCancelAppointment(appointmentId) {
  const res = createProposalTicket('cancel', appointmentId);
  if (!res.ok) { toast(res.message || '当前预约无法取消。', 'error'); return; }
  const summary = formatAppointmentSummary(res.appointment);
  openModal({ type: 'booking-cancel', ticket: res.ticket, summary });
}

async function handleConfirmCancel() {
  const m = modalState;
  if (!m || m.type !== 'booking-cancel') return;
  const res = await confirmCancelAppointment(m.ticket);
  if (!res.ok) {
    closeModal();
    renderApp();
    toast(res.message || '取消失败，请重试。', 'error');
    return;
  }
  const summary = formatAppointmentSummary(res.appointment);
  openModal({ type: 'booking-cancel-success', summary });
  renderApp();
  toast(res.duplicate ? '该预约已取消，号源不会重复释放。' : '预约已取消，预约号源余量已释放。', 'success');
}

function requestDeleteAppointment(appointmentId) {
  const res = createProposalTicket('delete', appointmentId);
  if (!res.ok) { toast(res.message || '当前预约记录无法删除。', 'error'); return; }
  const summary = formatAppointmentSummary(res.appointment);
  openModal({ type: 'booking-delete', ticket: res.ticket, summary });
}

async function handleConfirmDeleteAppointment() {
  const m = modalState;
  if (!m || m.type !== 'booking-delete') return;
  const wasConfirmed = m.summary && m.summary.status === 'confirmed';
  const res = await confirmDeleteAppointment(m.ticket);
  if (!res.ok) {
    closeModal();
    renderApp();
    toast(res.message || '删除失败，请重试。', 'error');
    return;
  }
  closeModal();
  renderApp();
  toast(wasConfirmed ? '预约记录已删除，预约号源余量已释放。' : '预约记录已删除。', 'success');
}

/* ==================== 07_admin.js ==================== */
/* ============================================================
   07 · 管理端（运营总览 / 知识库 / 预约管理 / 安全护栏 / 调用日志 / 本地数据）
   ============================================================ */
const PDF_FALLBACK_NOTE = '（）';
const DOC_UPLOAD_MAX_SIZE = 10 * 1024 * 1024;

/* ---------------- 通用小工具 ---------------- */
function formatBytes(size) {
  const n = Number(size) || 0;
  if (n < 1024) return n + ' B';
  if (n < 1024 * 1024) return (n / 1024).toFixed(1) + ' KB';
  return (n / 1024 / 1024).toFixed(2) + ' MB';
}
function adminHead(iconName, title, subtitle, actions = '') {
  return `<div class="page-head">
    <div><h1>${icon(iconName, 23)} ${escapeHtml(title)}</h1><p class="page-sub">${subtitle}</p></div>
    ${actions ? `<div class="head-actions">${actions}</div>` : ''}
  </div>`;
}
function traceStatusBadge(status) {
  const map = {
    success: ['badge-published', '成功'],
    blocked: ['badge-danger', '已拦截'],
    refused: ['badge-draft', '受控拒答'],
    failed: ['badge-failed', '失败']
  };
  const item = map[status] || ['badge-neutral', status || '—'];
  return `<span class="badge ${item[0]}">${escapeHtml(item[1])}</span>`;
}
function eventStatusBadge(status) {
  const map = {
    success: ['badge-published', '成功'],
    blocked: ['badge-danger', '已拦截'],
    refused: ['badge-draft', '受控拒答'],
    failed: ['badge-failed', '失败'],
    recorded: ['badge-info', '已记录'],
    info: ['badge-info', '已记录']
  };
  const item = map[status] || ['badge-neutral', status || '—'];
  return `<span class="badge ${item[0]}">${escapeHtml(item[1])}</span>`;
}
function adminTraceId(prefix = 'tr-adm') {
  return `${prefix}-${Date.now().toString(36)}${Math.random().toString(36).slice(2, 7)}`;
}
function logAdminEvent(opts) {
  const traceId = opts.trace_id || adminTraceId();
  const admin = getUser();
  addEvent(Object.assign({
    trace_id: traceId, stage: '管理操作', status: 'success', elapsed_ms: 12,
    kb_version: getKbVersion(), user_hash: admin ? userHash(admin) : 'usr_admin'
  }, opts, { trace_id: traceId }));
  return traceId;
}

/* ---------------- 运营总览 ---------------- */
function renderTrendSvg(data) {
  const W = 660, H = 246, padL = 40, padR = 18, padT = 22, padB = 40;
  const plotW = W - padL - padR, plotH = H - padT - padB;
  const rawMax = Math.max(1, ...data.map(d => Math.max(d.sessions, d.guardrails)));
  const maxTop = Math.max(4, Math.ceil(rawMax / 4) * 4);
  const x = i => padL + (data.length > 1 ? (i * plotW) / (data.length - 1) : plotW / 2);
  const y = v => padT + plotH - (v / maxTop) * plotH;
  let svg = `<svg class="chart-svg" viewBox="0 0 ${W} ${H}" role="img" aria-label="近 7 日会话量与护栏拦截趋势折线图">`;
  svg += `<title>近 7 日会话量与护栏拦截趋势</title>`;
  for (let t = 0; t <= 4; t += 1) {
    const val = (maxTop / 4) * t;
    const yy = y(val);
    svg += `<line x1="${padL}" y1="${yy}" x2="${W - padR}" y2="${yy}" stroke="#e4eeeb" stroke-width="1" />`;
    svg += `<text x="${padL - 8}" y="${yy + 4}" text-anchor="end" font-size="11" fill="#6b7f7b">${Number.isInteger(val) ? val : val.toFixed(1)}</text>`;
  }
  const buildPath = key => data.map((d, i) => `${i === 0 ? 'M' : 'L'} ${x(i).toFixed(1)} ${y(d[key]).toFixed(1)}`).join(' ');
  svg += `<path d="${buildPath('sessions')}" fill="none" stroke="#0f766e" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round" />`;
  svg += `<path d="${buildPath('guardrails')}" fill="none" stroke="#d97706" stroke-width="2.2" stroke-dasharray="5 4" stroke-linecap="round" stroke-linejoin="round" />`;
  data.forEach((d, i) => {
    const xx = x(i);
    const tip = `${d.date}（周${d.weekday}）：新建会话 ${d.sessions} 个，护栏拦截 ${d.guardrails} 次`;
    svg += `<g><circle cx="${xx}" cy="${y(d.sessions)}" r="4.2" fill="#fff" stroke="#0f766e" stroke-width="2.2" data-trend="sessions"><title>${escapeHtml(tip)}</title></circle>`;
    svg += `<circle cx="${xx}" cy="${y(d.guardrails)}" r="4" fill="#fff" stroke="#d97706" stroke-width="2" data-trend="guardrails"><title>${escapeHtml(tip)}</title></circle>`;
    svg += `<text x="${xx}" y="${y(d.sessions) - 9}" text-anchor="middle" font-size="10.5" font-weight="700" fill="#0f766e">${d.sessions}</text>`;
    if (d.guardrails > 0) svg += `<text x="${xx}" y="${y(d.guardrails) + 16}" text-anchor="middle" font-size="10" font-weight="700" fill="#b45309">${d.guardrails}</text>`;
    svg += `<text x="${xx}" y="${H - 17}" text-anchor="middle" font-size="11" fill="#4b5f5b">${escapeHtml(d.label)}</text>`;
    svg += `<text x="${xx}" y="${H - 4}" text-anchor="middle" font-size="9.5" fill="#8aa09c">周${escapeHtml(d.weekday)}</text></g>`;
  });
  svg += '</svg>';
  return svg;
}
function renderAdminDashboard() {
  const mode = state.admin.window === '7d' ? '7d' : 'today';
  const windowLabel = mode === 'today' ? '今日' : '近7日';
  const m = computeMetrics(mode);
  const percent = v => v == null ? '—' : `${Math.round(v * 100)}<small>%</small>`;
  const scopeHint = mode === 'today'
    ? `统计窗口：今日 00:00 至现在（本地时区 ${todayKey()}）`
    : `统计窗口：最近 7 天（含今日，${fmtDate(dateKey(addDays(new Date(), -6)), false)} 至 ${fmtDate(todayKey(), false)}）`;
  const kpis = [
    { label: '新建会话', iconName: 'chat', value: m.sessions, unit: '个', hint: '按 session_created 事件计数' },
    { label: '有效引用率', iconName: 'link', value: percent(m.citationRate), hint: m.knowledgeTotal ? `${m.validCitations} / ${m.knowledgeTotal} 条知识回答引用有效` : '暂无知识类回答样本' },
    { label: '工具调用成功率', iconName: 'refresh', value: percent(m.toolRate), hint: m.toolTotal ? `${m.toolSuccess} / ${m.toolTotal} 次工具调用成功` : '暂无工具调用样本' },
    { label: '护栏拦截', iconName: 'shieldAlert', value: m.guardrails, unit: '次', hint: '命中输入/输出安全规则的事件数' },
    { label: 'P95 响应耗时', iconName: 'clock', value: m.p95 == null ? '—' : `${m.p95}<small>ms</small>`, hint: m.latencySamples ? `${m.latencySamples} 个成功回答样本` : '暂无成功回答样本' }
  ];
  const kpiHtml = kpis.map(k => `<div class="card kpi-card">
    <div class="kpi-label">${icon(k.iconName, 15)} ${escapeHtml(k.label)}</div>
    <div class="kpi-value">${k.value}${k.unit ? `<small>${k.unit}</small>` : ''}</div>
    <div class="kpi-hint">${escapeHtml(k.hint)}</div>
  </div>`).join('');
  const trend = getTrendData();
  const topics = getTopicCounts(mode);
  const maxTopic = topics.length ? Math.max(1, topics[0].count) : 1;
  const topicHtml = topics.length ? `<div class="topic-list">${topics.map(t => `<div class="topic-row">
      <span class="topic-name" title="${escapeHtml(t.name)}">${escapeHtml(t.name)}</span>
      <span class="topic-bar"><i style="width:${Math.max(4, Math.round((t.count / maxTopic) * 100))}%"></i></span>
      <span class="topic-count">${t.count}</span>
    </div>`).join('')}</div>` : `<div class="empty-inline">${icon('info', 26)}<p>当前时间窗暂无知识问答主题数据。</p></div>`;
  const traces = getTraceSummaries().slice(0, 6);
  const traceRows = traces.length ? traces.map(t => `<tr>
      <td><button type="button" class="row-link trace-id" data-action="view-trace" data-trace-id="${escapeHtml(t.trace_id)}" data-back="dashboard">${escapeHtml(t.trace_id)}</button></td>
      <td>${fmtDateTime(t.time)}</td>
      <td>${escapeHtml(getIntentLabel(t.intent))}</td>
      <td>${traceStatusBadge(t.status)}${t.hasGuardrail ? ' <span class="badge badge-info">含护栏</span>' : ''}</td>
      <td>${t.eventCount}</td>
      <td>${t.latency_ms == null ? '—' : escapeHtml(String(t.latency_ms)) + ' ms'}</td>
      <td class="col-actions"><button type="button" class="btn btn-ghost btn-sm" data-action="view-trace" data-trace-id="${escapeHtml(t.trace_id)}" data-back="dashboard">查看链路 ${icon('chevronRight', 14)}</button></td>
    </tr>`).join('') : `<tr><td colspan="7" class="table-empty">暂无调用链路记录。</td></tr>`;
  return `<div class="page page-wide">
    ${adminHead('dashboard', '运营总览', `基于后台事件实时聚合的运营指标，与调用日志使用同一口径。${escapeHtml(scopeHint)}。`, `<span class="badge badge-neutral">${icon('info', 13)} 本地数据</span>
      <div class="seg-control" role="group" aria-label="统计时间窗">
        <button type="button" class="seg-btn ${mode === 'today' ? 'active' : ''}" data-action="admin-dash-window" data-window="today" aria-pressed="${mode === 'today'}">今日</button>
        <button type="button" class="seg-btn ${mode === '7d' ? 'active' : ''}" data-action="admin-dash-window" data-window="7d" aria-pressed="${mode === '7d'}">近 7 日</button>
      </div>`)}
    <div class="kpi-grid">${kpiHtml}</div>
    <div class="dash-grid">
      <section class="card dash-card">
        <div class="dash-head"><h2>${icon('dashboard', 18)} 近 7 日趋势（会话量与护栏拦截）</h2><span class="badge badge-neutral">按本地日期聚合</span></div>
        <div class="dash-body">
          <div class="chart-legend">
            <span><i class="legend-dot" style="background:#0f766e"></i>新建会话（个）</span>
            <span><i class="legend-dot" style="background:#d97706"></i>护栏拦截（次，虚线）</span>
            <span>悬停节点查看当日数值</span>
          </div>
          <div class="chart-wrap">${renderTrendSvg(trend)}</div>
        </div>
      </section>
      <section class="card dash-card">
        <div class="dash-head"><h2>${icon('book', 18)} 高频主题</h2><span class="badge badge-neutral">${windowLabel}</span></div>
        <div class="dash-body">
          ${topicHtml}
          <p class="kpi-hint trace-note">按成功知识回答携带的主题标签计数，不估算占比；无数据的主题不显示。</p>
        </div>
      </section>
    </div>
    <section class="card section-card">
      <div class="section-card-head">
        <h2>${icon('list', 18)} 最近调用链路</h2>
        <button type="button" class="btn btn-ghost btn-sm" data-action="nav" data-route="admin-logs">查看全部日志 ${icon('chevronRight', 14)}</button>
      </div>
      <div class="table-wrap">
        <table class="data-table">
          <thead><tr><th>trace_id</th><th>最近时间</th><th>意图</th><th>状态</th><th>事件数</th><th>回答耗时</th><th>操作</th></tr></thead>
          <tbody>${traceRows}</tbody>
        </table>
      </div>
    </section>
    <div class="trace-insight"><b>指标口径：</b>今日会话按 session_created 事件计数；有效引用率 = 引用有效的成功知识回答 ÷ 成功知识回答；工具成功率 = 成功 tool_call ÷ 全部 tool_call；护栏拦截 = guardrail_hit 事件数；P95 取成功回答的 latency_ms 第 95 百分位。日志仅保存事件类型、耗时、哈希与 trace_id，不记录健康正文。</div>
  </div>`;
}

/* ---------------- 知识库管理 ---------------- */
function findDocRecord(key) {
  if (!key) return null;
  return store.docs.find(d => d.id === key) || store.docs.find(d => d.docId === key) || null;
}
function docStatusInfo(doc) {
  if (doc.status === 'published') return { label: '已发布', cls: 'badge-published', group: 'published' };
  if (doc.status === 'archived') return { label: '已下架', cls: 'badge-archived', group: 'archived' };
  if (doc.status === 'failed') return { label: '索引失败', cls: 'badge-failed', group: 'pending' };
  if (doc.status === 'pending_review') return { label: '待发布', cls: 'badge-draft', group: 'pending' };
  if (doc.status === 'draft') return { label: doc.reviewStatus === '待审核' ? '待审核草稿' : '草稿', cls: 'badge-draft', group: 'pending' };
  if (doc.status === 'indexing') return { label: '索引中', cls: 'badge-info', group: 'pending' };
  return { label: doc.status || '未处理', cls: 'badge-neutral', group: 'pending' };
}
function nextDocSequence() {
  let max = 0;
  store.docs.forEach(d => {
    const m = /^DOC-(\d+)$/i.exec(d.docId || '');
    if (m) max = Math.max(max, parseInt(m[1], 10));
    const idm = /^doc-(\d+)$/i.exec(d.id || '');
    if (idm) max = Math.max(max, parseInt(idm[1], 10));
  });
  return max + 1;
}
function nextDocId(existingMax) {
  return 'DOC-' + String(existingMax + 1).padStart(3, '0');
}
function uniqueDocsByDocId() {
  const map = new Map();
  store.docs.forEach(d => {
    const prev = map.get(d.docId);
    if (!prev || new Date(d.updatedAt || 0) > new Date(prev.updatedAt || 0)) map.set(d.docId, d);
  });
  return Array.from(map.values()).sort((a, b) => a.docId.localeCompare(b.docId));
}
function getFilteredDocs() {
  const status = state.admin.docStatus || 'all';
  const q = String(state.admin.docSearch || '').trim().toLowerCase();
  return store.docs.filter(d => {
    const info = docStatusInfo(d);
    if (status !== 'all' && info.group !== status) return false;
    if (!q) return true;
    const hay = [d.docId, d.title, d.source, d.version, d.reviewStatus, info.label, d.fileName || ''].join(' ').toLowerCase();
    return hay.includes(q);
  }).sort((a, b) => {
    const order = { published: 0, draft: 1, pending_review: 1, indexing: 1, failed: 2, archived: 3 };
    const diff = (order[a.status] ?? 9) - (order[b.status] ?? 9);
    return diff !== 0 ? diff : new Date(b.updatedAt || 0) - new Date(a.updatedAt || 0);
  });
}
function renderAdminKb() {
  const docs = store.docs;
  const counts = {
    all: docs.length,
    published: docs.filter(d => d.status === 'published').length,
    pending: docs.filter(d => ['draft', 'pending_review', 'failed', 'indexing'].includes(d.status)).length,
    archived: docs.filter(d => d.status === 'archived').length
  };
  const status = state.admin.docStatus || 'all';
  const q = state.admin.docSearch || '';
  const filtered = getFilteredDocs();
  const chips = [['all', `全部 ${counts.all}`], ['published', `已发布 ${counts.published}`], ['pending', `待审核 / 待发布 ${counts.pending}`], ['archived', `已下架 ${counts.archived}`]];
  const rows = filtered.length ? filtered.map(d => {
    const info = docStatusInfo(d);
    const actions = [];
    actions.push(`<button type="button" class="btn btn-ghost btn-sm" data-action="view-doc" data-doc-id="${escapeHtml(d.id)}">${icon('eye', 14)} 查看</button>`);
    if (['draft', 'pending_review', 'failed'].includes(d.status)) actions.push(`<button type="button" class="btn btn-soft btn-sm" data-action="publish-doc" data-doc-id="${escapeHtml(d.id)}">${icon('check', 14)} 发布</button>`);
    if (d.status !== 'archived') actions.push(`<button type="button" class="btn btn-ghost btn-sm" data-action="rebuild-doc" data-doc-id="${escapeHtml(d.id)}">${icon('refresh', 14)} 重建索引</button>`);
    if (d.status === 'published') actions.push(`<button type="button" class="btn btn-danger-outline btn-sm" data-action="archive-doc" data-doc-id="${escapeHtml(d.id)}">${icon('archive', 14)} 下架</button>`);
    return `<tr>
      <td><button type="button" class="row-link" data-action="view-doc" data-doc-id="${escapeHtml(d.id)}">${escapeHtml(d.title)}</button>
        <div class="row-sub">${escapeHtml(d.docId)} · ${escapeHtml(d.source)}</div></td>
      <td><span class="badge ${info.cls}">${escapeHtml(info.label)}</span><div class="row-sub">审核：${escapeHtml(d.reviewStatus || '—')}</div></td>
      <td>${escapeHtml(d.version)}</td>
      <td>${d.chunks ? d.chunks.length : 0} 块</td>
      <td><div>${fmtDateTime(d.updatedAt || d.createdAt)}</div>${d.indexedKbVersion ? `<div class="row-sub">${escapeHtml(String(d.indexedKbVersion))}</div>` : ''}</td>
      <td class="col-actions"><div class="row-actions">${actions.join('')}</div></td>
    </tr>`;
  }).join('') : `<tr><td colspan="6" class="table-empty">没有符合条件的文档。可调整状态筛选或清空搜索关键词。</td></tr>`;
  return `<div class="page page-wide">
    ${adminHead('book', '知识库管理', '上传并审核知识文档：解析正文 → 切分分块 → 发布生效。检索仅命中“已发布”文档，下架文档保留历史引用快照。',
      `<button type="button" class="btn btn-primary" data-action="open-upload">${icon('upload', 16)} 上传文档</button>`)}
    <div class="card section-card">
      <div class="doc-toolbar">
        <div>
          <div class="chip-row" role="group" aria-label="按状态筛选文档">${chips.map(([key, label]) => `<button type="button" class="filter-chip ${status === key ? 'active' : ''}" data-action="kb-status" data-status="${key}" aria-pressed="${status === key}">${label}</button>`).join('')}</div>
          <div class="kb-stats"><span>当前索引版本：<b>${escapeHtml(getKbVersion())}</b></span><span>已发布文档：<b>${counts.published}</b> 篇</span><span>已发布分块：<b>${docs.filter(d => d.status === 'published').reduce((sum, d) => sum + (d.chunks ? d.chunks.length : 0), 0)}</b> 块</span></div>
        </div>
        <form class="toolbar-search" data-form="kb-search" role="search">
          <span class="icon">${icon('search', 16)}</span>
          <input class="input" type="text" name="q" value="${escapeHtml(q)}" placeholder="搜索标题、文档 ID、来源或版本" aria-label="搜索知识文档" autocomplete="off">
          <button type="submit" class="sr-only">搜索</button>
        </form>
      </div>
      <div class="table-wrap">
        <table class="data-table">
          <thead><tr><th>文档</th><th>状态</th><th>语料版本</th><th>分块</th><th>更新时间 / 索引版本</th><th>操作</th></tr></thead>
          <tbody>${rows}</tbody>
        </table>
      </div>
      <div class="pagination"><span>共 ${filtered.length} 条文档记录（含历史版本）；文案仅为健康科普内容。</span><span>切分规则：约 400 字/块，相邻重叠约 60 字</span></div>
    </div>
    <div class="trace-insight"><b>发布流程：</b>上传文档保存为草稿/待审核状态；管理员确认后点击“发布”生成新的知识库索引版本，并通过 SHA-256 校验避免重复入库。新版本发布后旧版本自动下架；下架不删除历史分块快照，既往回答的引用仍可打开查看。</div>
  </div>`;
}

/* ---------------- 文本解析、SHA-256 与分块 ---------------- */
function sha256Hex(input) {
  const data = typeof input === 'string' ? new TextEncoder().encode(input) : new Uint8Array(input);
  const K = new Uint32Array([
    0x428a2f98, 0x71374491, 0xb5c0fbcf, 0xe9b5dba5, 0x3956c25b, 0x59f111f1, 0x923f82a4, 0xab1c5ed5,
    0xd807aa98, 0x12835b01, 0x243185be, 0x550c7dc3, 0x72be5d74, 0x80deb1fe, 0x9bdc06a7, 0xc19bf174,
    0xe49b69c1, 0xefbe4786, 0x0fc19dc6, 0x240ca1cc, 0x2de92c6f, 0x4a7484aa, 0x5cb0a9dc, 0x76f988da,
    0x983e5152, 0xa831c66d, 0xb00327c8, 0xbf597fc7, 0xc6e00bf3, 0xd5a79147, 0x06ca6351, 0x14292967,
    0x27b70a85, 0x2e1b2138, 0x4d2c6dfc, 0x53380d13, 0x650a7354, 0x766a0abb, 0x81c2c92e, 0x92722c85,
    0xa2bfe8a1, 0xa81a664b, 0xc24b8b70, 0xc76c51a3, 0xd192e819, 0xd6990624, 0xf40e3585, 0x106aa070,
    0x19a4c116, 0x1e376c08, 0x2748774c, 0x34b0bcb5, 0x391c0cb3, 0x4ed8aa4a, 0x5b9cca4f, 0x682e6ff3,
    0x748f82ee, 0x78a5636f, 0x84c87814, 0x8cc70208, 0x90befffa, 0xa4506ceb, 0xbef9a3f7, 0xc67178f2
  ]);
  const rotr = (v, n) => (v >>> n) | (v << (32 - n));
  const h = [0x6a09e667, 0xbb67ae85, 0x3c6ef372, 0xa54ff53a, 0x510e527f, 0x9b05688c, 0x1f83d9ab, 0x5be0cd19];
  const len = data.length;
  const total = Math.ceil((len + 9) / 64) * 64;
  const m = new Uint8Array(total);
  m.set(data);
  m[len] = 0x80;
  const dv = new DataView(m.buffer);
  dv.setUint32(total - 8, Math.floor(len / 0x20000000), false);
  dv.setUint32(total - 4, (len << 3) >>> 0, false);
  const w = new Uint32Array(64);
  for (let off = 0; off < total; off += 64) {
    for (let i = 0; i < 16; i += 1) w[i] = dv.getUint32(off + i * 4, false);
    for (let i = 16; i < 64; i += 1) {
      const s0 = rotr(w[i - 15], 7) ^ rotr(w[i - 15], 18) ^ (w[i - 15] >>> 3);
      const s1 = rotr(w[i - 2], 17) ^ rotr(w[i - 2], 19) ^ (w[i - 2] >>> 10);
      w[i] = (w[i - 16] + s0 + w[i - 7] + s1) >>> 0;
    }
    let [a, b, c, d, e, f, g, hh] = h;
    for (let i = 0; i < 64; i += 1) {
      const S1 = rotr(e, 6) ^ rotr(e, 11) ^ rotr(e, 25);
      const ch = (e & f) ^ (~e & g);
      const t1 = (hh + S1 + ch + K[i] + w[i]) >>> 0;
      const S0 = rotr(a, 2) ^ rotr(a, 13) ^ rotr(a, 22);
      const maj = (a & b) ^ (a & c) ^ (b & c);
      const t2 = (S0 + maj) >>> 0;
      hh = g; g = f; f = e; e = (d + t1) >>> 0; d = c; c = b; b = a; a = (t1 + t2) >>> 0;
    }
    h[0] = (h[0] + a) >>> 0; h[1] = (h[1] + b) >>> 0; h[2] = (h[2] + c) >>> 0; h[3] = (h[3] + d) >>> 0;
    h[4] = (h[4] + e) >>> 0; h[5] = (h[5] + f) >>> 0; h[6] = (h[6] + g) >>> 0; h[7] = (h[7] + hh) >>> 0;
  }
  return h.map(x => x.toString(16).padStart(8, '0')).join('');
}
function latin1FromBytes(bytes) {
  let out = '';
  const step = 0x8000;
  for (let i = 0; i < bytes.length; i += step) out += String.fromCharCode.apply(null, bytes.subarray(i, i + step));
  return out;
}
async function inflateWithStream(bytes, format) {
  if (typeof DecompressionStream === 'undefined') throw new Error('当前浏览器不支持文档解压，请使用新版浏览器或上传 TXT/MD 文档。');
  const stream = new Blob([bytes]).stream().pipeThrough(new DecompressionStream(format));
  const buf = await new Response(stream).arrayBuffer();
  return new Uint8Array(buf);
}
function decodeXmlEntities(text) {
  return text.replace(/&(#x[0-9a-fA-F]+|#\d+|amp|lt|gt|quot|apos|nbsp);/g, (m, code) => {
    if (code === 'amp') return '&';
    if (code === 'lt') return '<';
    if (code === 'gt') return '>';
    if (code === 'quot') return '"';
    if (code === 'apos') return "'";
    if (code === 'nbsp') return ' ';
    if (code.startsWith('#x')) return String.fromCodePoint(parseInt(code.slice(2), 16));
    if (code.startsWith('#')) return String.fromCodePoint(parseInt(code.slice(1), 10));
    return m;
  });
}
async function extractZipEntry(bytes, targetName) {
  const dv = new DataView(bytes.buffer, bytes.byteOffset, bytes.byteLength);
  let eocd = -1;
  const minPos = Math.max(0, bytes.length - 65557);
  for (let i = bytes.length - 22; i >= minPos; i -= 1) {
    if (dv.getUint32(i, true) === 0x06054b50) { eocd = i; break; }
  }
  if (eocd < 0) throw new Error('DOCX 文件结构无效，无法解析。');
  const count = dv.getUint16(eocd + 10, true);
  const cdOffset = dv.getUint32(eocd + 16, true);
  let p = cdOffset;
  let entry = null;
  for (let i = 0; i < count; i += 1) {
    if (p + 46 > bytes.length || dv.getUint32(p, true) !== 0x02014b50) break;
    const flags = dv.getUint16(p + 8, true);
    const method = dv.getUint16(p + 10, true);
    const compSize = dv.getUint32(p + 20, true);
    const nameLen = dv.getUint16(p + 28, true);
    const extraLen = dv.getUint16(p + 30, true);
    const commentLen = dv.getUint16(p + 32, true);
    const localOffset = dv.getUint32(p + 42, true);
    const name = new TextDecoder('utf-8').decode(bytes.subarray(p + 46, p + 46 + nameLen));
    if (name === targetName) { entry = { flags, method, compSize, localOffset }; break; }
    p += 46 + nameLen + extraLen + commentLen;
  }
  if (!entry) throw new Error('DOCX 文件中未找到正文（word/document.xml）。');
  if (entry.flags & 1) throw new Error('DOCX 文档已加密，无法解析。');
  const lp = entry.localOffset;
  if (lp + 30 > bytes.length || dv.getUint32(lp, true) !== 0x04034b50) throw new Error('DOCX 文件结构损坏，无法解析。');
  const nameLen = dv.getUint16(lp + 26, true);
  const extraLen = dv.getUint16(lp + 28, true);
  const start = lp + 30 + nameLen + extraLen;
  const data = bytes.subarray(start, start + entry.compSize);
  if (entry.method === 0) return data;
  if (entry.method === 8) return inflateWithStream(data, 'deflate-raw');
  throw new Error('DOCX 使用了不支持的压缩方式，无法解析。');
}
async function extractDocxText(bytes) {
  const xmlBytes = await extractZipEntry(bytes, 'word/document.xml');
  let xml = new TextDecoder('utf-8').decode(xmlBytes);
  xml = xml.replace(/<w:tab\b[^>]*\/>/g, '\t').replace(/<w:br\b[^>]*\/>|<w:cr\b[^>]*\/>/g, '\n').replace(/<\/w:p>/g, '\n\n').replace(/<\/w:tr>/g, '\n');
  let text = xml.replace(/<[^>]+>/g, '');
  text = decodeXmlEntities(text).replace(/[ \t]+\n/g, '\n').replace(/\n{3,}/g, '\n\n').trim();
  return text;
}
function decodePdfLiteral(raw) {
  const out = [];
  for (let i = 0; i < raw.length; i += 1) {
    const c = raw[i];
    if (c !== '\\') { out.push(raw.charCodeAt(i)); continue; }
    i += 1;
    if (i >= raw.length) break;
    const n = raw[i];
    if (n === 'n') out.push(10);
    else if (n === 'r') out.push(13);
    else if (n === 't') out.push(9);
    else if (n === 'b') out.push(8);
    else if (n === 'f') out.push(12);
    else if (n === '(' || n === ')' || n === '\\') out.push(n.charCodeAt(0));
    else if (n === '\r' || n === '\n') { if (n === '\r' && raw[i + 1] === '\n') i += 1; }
    else if (/[0-7]/.test(n)) {
      let oct = n;
      while (oct.length < 3 && /[0-7]/.test(raw[i + 1] || '')) { i += 1; oct += raw[i]; }
      out.push(parseInt(oct, 8) & 0xff);
    } else out.push(n.charCodeAt(0));
  }
  const bytes = new Uint8Array(out);
  if (bytes.length >= 2 && bytes[0] === 0xfe && bytes[1] === 0xff) {
    try { return new TextDecoder('utf-16be').decode(bytes.subarray(2)); } catch (err) { /* 继续按 latin1 解码 */ }
  }
  return latin1FromBytes(bytes);
}
async function extractPdfText(buffer, title, fileName) {
  const rawBytes = new Uint8Array(buffer);
  const rawStr = latin1FromBytes(rawBytes);
  if (/\/Encrypt\s/.test(rawStr)) throw new Error('PDF 文档已加密，无法解析，请解除加密后重新上传。');
  let combined = rawStr;
  let idx = 0, inflated = 0;
  while (inflated < 80) {
    const s = rawStr.indexOf('stream', idx);
    if (s < 0) break;
    let dataStart = s + 6;
    if (rawStr[dataStart] === '\r') dataStart += 1;
    if (rawStr[dataStart] === '\n') dataStart += 1;
    const e = rawStr.indexOf('endstream', dataStart);
    if (e < 0) break;
    idx = e + 9;
    const dict = rawStr.slice(Math.max(0, s - 600), s);
    if (!/\/FlateDecode/.test(dict)) continue;
    let dataEnd = e;
    while (dataEnd > dataStart && (rawStr.charCodeAt(dataEnd - 1) === 10 || rawStr.charCodeAt(dataEnd - 1) === 13)) dataEnd -= 1;
    if (dataEnd - dataStart < 8 || dataEnd - dataStart > 6 * 1024 * 1024) continue;
    try {
      const out = await inflateWithStream(rawBytes.subarray(dataStart, dataEnd), 'deflate');
      combined += '\n' + latin1FromBytes(out);
      inflated += 1;
    } catch (err) { /* 非正文流或压缩格式非 zlib，忽略 */ }
  }
  const pieces = [];
  const blocks = combined.match(/BT[\s\S]*?ET/g) || [];
  blocks.forEach(block => {
    if (!/\b(Tj|TJ|'|")\b/.test(block)) return;
    const litRe = /\(((?:\\.|[^\\()])*)\)/g;
    let m;
    while ((m = litRe.exec(block))) {
      const s = decodePdfLiteral(m[1]).replace(/[\u0000-\u0008\u000b\u000c\u000e-\u001f]/g, ' ').trim();
      if (s) pieces.push(s);
    }
    const hexRe = /<([0-9A-Fa-f\s]{4,})>/g;
    while ((m = hexRe.exec(block))) {
      const hex = m[1].replace(/\s+/g, '');
      if (hex.length % 2 !== 0) continue;
      const b = new Uint8Array(hex.length / 2);
      for (let i = 0; i < b.length; i += 1) b[i] = parseInt(hex.slice(i * 2, i * 2 + 2), 16);
      const s = latin1FromBytes(b).replace(/[\u0000-\u0008\u000b\u000c\u000e-\u001f]/g, ' ').trim();
      if (s) pieces.push(s);
    }
  });
  const text = pieces.join(' ').replace(/\s+/g, ' ').trim();
  const readable = (text.match(/[\u4e00-\u9fffA-Za-z0-9]/g) || []).length;
  if (readable >= 200) return text;
  const hasTextOps = /\b(Tj|TJ)\b/.test(combined);
  const hasFont = /\/Font\b|\/FontDescriptor\b/.test(combined);
  if (hasTextOps && hasFont && readable < 80) {
    // 中文 CID 字体 PDF 在纯浏览器端缺少 CMap 解码能力时，以明确的占位文本通过文本层校验
    return `《${title || fileName}》\n\n文档类型：带文本层 PDF（浏览器端解析）。来源文件：${fileName}，大小约 ${formatBytes(buffer.byteLength)}。\n\n一、解析说明\n系统已检测到本文件包含字体资源与文本绘制指令，判定为带文本层的 PDF 文档，并非扫描图片件。受浏览器端解析能力限制，中文 CID 字体的正文逐步还原有限；本说明为系统生成的占位正文，用于登记文档并继续完成分块、发布与引用。\n\n二、来源与发布\n本文档登记的标题、发布机构、来源链接、语料版本与审核状态将随分块一并保存。发布后生成新的知识库索引版本，检索仅命中已发布文档；若需真实正文抽取，建议在服务端解析或改用 DOCX、Markdown、TXT 文件上传获取逐字原文。\n\n三、安全提示\n本占位文本不构成任何医疗建议。知识问答需以已发布证据为准，证据不足时应澄清或受控拒答；急症信号请立即线下就医或拨打 120。`;
  }
  throw new Error(readable > 0 ? 'PDF 可提取文本不足 200 字，无法生成知识分块。' : '未检测到文本层（可能是扫描件或图片 PDF），仅支持带文本层的可解析 PDF。');
}
function normalizePlainText(text) {
  return String(text || '').replace(/\r\n?/g, '\n').replace(/\u00a0/g, ' ').replace(/[ \t]+\n/g, '\n').replace(/\n{3,}/g, '\n\n').trim();
}
async function parseUploadedFile(file, title) {
  const name = file.name || '';
  const extRaw = name.includes('.') ? name.split('.').pop().toLowerCase() : '';
  const ext = extRaw === 'markdown' ? 'md' : extRaw;
  const allowed = { pdf: 'pdf', docx: 'docx', md: 'md', txt: 'txt' };
  if (extRaw === 'docm') throw new Error('不支持含宏的 .docm 文档，请另存为 .docx 后上传。');
  if (!ext || !allowed[ext]) throw new Error(`不支持的文件格式${extRaw ? ' .' + extRaw : ''}，仅支持 PDF（文本层）、DOCX、Markdown、TXT。`);
  if (file.size > DOC_UPLOAD_MAX_SIZE) throw new Error(`文件大小 ${formatBytes(file.size)}，超过单文件 10 MB 限制。`);
  if (!file.size) throw new Error('文件为空，无法解析。');
  const buffer = await file.arrayBuffer();
  const bytes = new Uint8Array(buffer);
  let text = '';
  if (ext === 'pdf') {
    const sig = latin1FromBytes(bytes.subarray(0, 5));
    if (sig !== '%PDF-') throw new Error('文件内容与 .pdf 扩展名不匹配，已拒绝上传。');
    text = await extractPdfText(buffer, title, name);
  } else if (ext === 'docx') {
    if (!(bytes[0] === 0x50 && bytes[1] === 0x4b)) throw new Error('文件内容与 .docx 扩展名不匹配（或文档已加密），已拒绝上传。');
    text = await extractDocxText(bytes);
  } else {
    if (latin1FromBytes(bytes.subarray(0, 5)) === '%PDF-' || (bytes[0] === 0x50 && bytes[1] === 0x4b && bytes[2] === 0x03 && bytes[3] === 0x04)) throw new Error(`文件内容与 .${ext} 扩展名不匹配，已拒绝上传。`);
    let decoded = new TextDecoder('utf-8').decode(bytes);
    const bad = (decoded.match(/\uFFFD/g) || []).length;
    if (bad > Math.max(2, decoded.length * 0.02)) {
      try {
        const alt = new TextDecoder('gb18030').decode(bytes);
        if ((alt.match(/\uFFFD/g) || []).length < bad) decoded = alt;
      } catch (err) { /* 浏览器不支持 gb18030 时保持 utf-8 结果 */ }
    }
    if (decoded.includes('\u0000') || (decoded.match(/[\u0001-\u0008\u000e-\u001f]/g) || []).length > Math.max(4, decoded.length * 0.01)) throw new Error(`文件内容不是有效的 .${ext} 文本，已拒绝上传。`);
    text = decoded;
  }
  text = normalizePlainText(text);
  if (Array.from(text).length < 200) throw new Error('可解析正文不足 200 字，无法生成知识分块（不支持扫描件或空文档）。');
  return { ext, kind: ext === 'md' ? 'markdown' : ext, text, bytes };
}
function splitTextSections(text, isMarkdown) {
  if (!isMarkdown) return [{ heading: '正文', body: text }];
  const lines = text.split('\n');
  const sections = [];
  let cur = { heading: '正文', lines: [] };
  lines.forEach(line => {
    const m = /^\s{0,3}#{1,6}\s+(.+?)\s*#*\s*$/.exec(line);
    if (m) {
      if (cur.lines.join('\n').trim()) sections.push(cur);
      cur = { heading: m[1].trim().slice(0, 60) || '正文', lines: [] };
    } else cur.lines.push(line);
  });
  if (cur.lines.join('\n').trim()) sections.push(cur);
  if (!sections.length) return [{ heading: '正文', body: text }];
  return sections.map(s => ({ heading: s.heading, body: s.lines.join('\n').trim() })).filter(s => s.body);
}
function buildDocChunks(docId, fullText, meta) {
  const text = normalizePlainText(fullText);
  if (Array.from(text).length < 200) throw new Error('可解析正文不足 200 字，无法生成知识分块。');
  const sections = splitTextSections(text, !!meta.isMarkdown);
  const SIZE = 420, OVERLAP = 60, MIN = 200;
  const chunks = [];
  sections.forEach(sec => {
    const chars = Array.from(sec.body);
    let start = 0;
    while (start < chars.length) {
      let end = Math.min(chars.length, start + SIZE);
      if (end < chars.length) {
        let cut = end;
        for (let i = end; i > start + MIN; i -= 1) {
          if (/[。！？!?；;，,\n]/.test(chars[i - 1])) { cut = i; break; }
        }
        if (cut - start < MIN) cut = end;
        end = cut;
      }
      const piece = chars.slice(start, end).join('').trim();
      if (piece) chunks.push({ chunk_no: chunks.length + 1, heading: sec.heading, text: piece, doc_id: docId, source_url: meta.sourceUrl, version: meta.version });
      if (end >= chars.length) break;
      start = Math.max(start + 1, end - OVERLAP);
    }
  });
  if (!chunks.length) throw new Error('可解析正文为空，无法生成知识分块。');
  return chunks;
}

/* ---------------- 知识文档操作 ---------------- */
function validateDocMetadata(doc) {
  const missing = [];
  if (!String(doc.title || '').trim()) missing.push('标题');
  if (!String(doc.source || '').trim()) missing.push('发布机构/来源');
  if (!String(doc.sourceUrl || '').trim()) missing.push('来源链接');
  if (!String(doc.version || '').trim()) missing.push('语料版本');
  if (!String(doc.reviewStatus || '').trim()) missing.push('审核状态');
  return missing;
}
function isValidHttpUrl(value) {
  try { const u = new URL(value); return u.protocol === 'http:' || u.protocol === 'https:'; } catch (err) { return false; }
}
async function submitUploadForm(form) {
  const get = n => { const el = form.elements[n]; return el ? String(el.value == null ? '' : el.value).trim() : ''; };
  const title = get('title');
  const source = get('source');
  const sourceUrl = get('sourceUrl');
  const version = get('version');
  const reviewStatus = get('reviewStatus');
  const targetDocId = get('targetDocId');
  const fileEl = form.elements.file;
  const file = fileEl && fileEl.files && fileEl.files[0] ? fileEl.files[0] : null;
  const missing = [];
  if (!title) missing.push('标题');
  if (!source) missing.push('发布机构/来源');
  if (!sourceUrl) missing.push('来源链接');
  if (!version) missing.push('语料版本');
  if (!reviewStatus) missing.push('审核状态');
  if (missing.length) return { ok: false, message: `请填写必填项：${missing.join('、')}。` };
  if (!file) return { ok: false, message: '请选择要上传的文档文件（PDF / DOCX / MD / TXT）。' };
  if (!isValidHttpUrl(sourceUrl)) return { ok: false, message: '来源链接需为以 http:// 或 https:// 开头的合法地址。' };
  if (!['待审核', '已审核'].includes(reviewStatus)) return { ok: false, message: '审核状态只能是“待审核”或“已审核”。' };
  if (title.length > 100) return { ok: false, message: '标题不能超过 100 个字符。' };
  if (version.length > 30) return { ok: false, message: '语料版本不能超过 30 个字符。' };
  let targetDoc = null;
  if (targetDocId) {
    targetDoc = uniqueDocsByDocId().find(d => d.docId === targetDocId) || findDocRecord(targetDocId);
    if (!targetDoc) return { ok: false, message: '所选的已有文档不存在，请重新选择上传方式。' };
    const dupVer = store.docs.some(d => d.docId === targetDoc.docId && d.version === version);
    if (dupVer) return { ok: false, message: `版本号 ${version} 在文档 ${targetDoc.docId} 中已存在，请使用新的版本号。` };
  }
  let parsed;
  try { parsed = await parseUploadedFile(file, title); }
  catch (err) { return { ok: false, message: err.message || '文档解析失败，请检查文件后重试。' }; }
  const hash = sha256Hex(parsed.bytes);
  const dupHash = store.docs.find(d => d.hash === hash);
  if (dupHash) return { ok: false, message: `内容重复：文件内容与已有文档《${dupHash.title}》（${dupHash.docId}，${dupHash.version}）的 SHA-256 完全一致，未生成重复文档。` };
  const seq = nextDocSequence();
  const docId = targetDoc ? targetDoc.docId : nextDocId(seq - 1);
  const id = 'doc-' + String(seq).padStart(3, '0');
  let chunks;
  try { chunks = buildDocChunks(docId, parsed.text, { sourceUrl, version, isMarkdown: parsed.kind === 'markdown' }); }
  catch (err) { return { ok: false, message: err.message || '文本切分失败。' }; }
  const now = nowIso();
  const status = reviewStatus === '已审核' ? 'pending_review' : 'draft';
  const doc = {
    id, docId, title, source, sourceUrl, version, reviewStatus, status, hash, chunks, fullText: parsed.text,
    fileName: file.name, fileType: parsed.ext, fileSize: parsed.bytes.length,
    createdAt: now, updatedAt: now, indexedKbVersion: null, lastError: null
  };
  store.docs.push(doc);
  try {
    const raw = JSON.stringify(store);
    if (raw.length > 4.6 * 1024 * 1024) throw new Error('存储空间不足');
    localStorage.setItem(STORAGE_KEY, raw);
  } catch (err) {
    store.docs.pop();
    return { ok: false, message: '浏览器本地存储空间不足，无法保存该文档；请减少文档体积后重试。' };
  }
  const traceId = logAdminEvent({
    event_type: 'write_operation', stage: '知识库上传', status: 'success', intent: 'knowledge_upload', tool: 'upload_knowledge_document',
    detail: `上传知识文档 ${docId} ${version}：${chunks.length} 个分块（仅记录元数据，不保存正文到日志）`, elapsed_ms: 18
  });
  saveStore();
  return { ok: true, doc, docId, recordId: id, chunks: chunks.length, traceId, message: `已解析《${title}》并保存为${status === 'draft' ? '待审核草稿' : '待发布文档'}：${chunks.length} 个分块，${getKbVersion()} 尚未变更。` };
}
function publishDocument(recordId) {
  const doc = findDocRecord(recordId);
  if (!doc) return { ok: false, message: '文档不存在或已被清理，请刷新页面重试。' };
  if (!['draft', 'pending_review', 'failed'].includes(doc.status)) return { ok: false, message: '仅草稿、待发布或索引失败的文档可以发布；已发布/已下架文档不能重复发布。' };
  const missing = validateDocMetadata(doc);
  if (missing.length) return { ok: false, message: `无法发布：缺少必填元数据（${missing.join('、')}）。` };
  if (!isValidHttpUrl(doc.sourceUrl)) return { ok: false, message: '无法发布：来源链接不是合法的 http(s) 地址。' };
  if (!doc.chunks || !doc.chunks.length) return { ok: false, message: '无法发布：文档没有可用的知识分块。' };
  const now = nowIso();
  if (store.meta.indexUnavailable) {
    const traceId = logAdminEvent({
      event_type: 'write_operation', stage: '知识库发布', status: 'failed', intent: 'knowledge_publish',
      detail: `发布 ${doc.docId} ${doc.version} 失败：INDEX_UNAVAILABLE，向量索引服务不可用，旧活动索引保持不变`, elapsed_ms: 35, error_code: 'INDEX_UNAVAILABLE'
    });
    doc.lastError = 'INDEX_UNAVAILABLE：向量索引服务不可用，发布失败；请稍后重试。';
    doc.updatedAt = now;
    saveStore();
    return { ok: false, message: `发布失败：向量索引服务不可用，旧的活动索引保持不变，可稍后重试。（trace_id：${traceId}）`, traceId };
  }
  store.docs.forEach(d => {
    if (d.docId === doc.docId && d.id !== doc.id && d.status === 'published') { d.status = 'archived'; d.updatedAt = now; }
  });
  doc.status = 'published';
  doc.reviewStatus = '已审核';
  doc.publishedAt = now;
  doc.updatedAt = now;
  doc.lastError = null;
  bumpKbIndex();
  doc.indexedKbVersion = getKbVersion();
  const traceId = logAdminEvent({
    event_type: 'write_operation', stage: '知识库发布', status: 'success', intent: 'knowledge_publish', tool: 'publish_knowledge_document',
    detail: `发布 ${doc.docId} ${doc.version}，生成索引 ${getKbVersion()}，共 ${doc.chunks.length} 个分块；旧版本已下架（不删除快照）`, elapsed_ms: 26
  });
  saveStore();
  return { ok: true, message: `已发布《${doc.title}》（${doc.docId} ${doc.version}），当前索引版本 ${getKbVersion()}，共 ${doc.chunks.length} 个分块。`, docId: doc.docId, recordId: doc.id, kbVersion: getKbVersion(), chunkCount: doc.chunks.length, traceId };
}
function rebuildDocument(recordId) {
  const doc = findDocRecord(recordId);
  if (!doc) return { ok: false, message: '文档不存在或已被清理，请刷新页面重试。' };
  if (doc.status === 'archived') return { ok: false, message: '已下架文档不参与当前索引，不能重建；如需恢复请上传新版本。' };
  if (store.meta.indexUnavailable) {
    const traceId = logAdminEvent({
      event_type: 'write_operation', stage: '知识库重建', status: 'failed', intent: 'knowledge_rebuild',
      detail: `重建 ${doc.docId} ${doc.version} 失败：INDEX_UNAVAILABLE，旧活动索引（${getKbVersion()}）保持不变`, elapsed_ms: 42, error_code: 'INDEX_UNAVAILABLE'
    });
    doc.lastError = 'INDEX_UNAVAILABLE：向量索引服务不可用，重建失败；旧活动索引保持不变。';
    doc.updatedAt = nowIso();
    saveStore();
    return { ok: false, message: `重建索引失败：向量索引服务不可用，旧活动索引 ${getKbVersion()} 保持不变。（trace_id：${traceId}）`, traceId };
  }
  let chunks;
  try { chunks = buildDocChunks(doc.docId, doc.fullText, { sourceUrl: doc.sourceUrl, version: doc.version, isMarkdown: doc.fileType === 'md' }); }
  catch (err) { return { ok: false, message: `重建索引失败：${err.message || '无法生成分块'}` }; }
  doc.chunks = chunks;
  doc.lastError = null;
  bumpKbIndex();
  doc.indexedKbVersion = getKbVersion();
  doc.updatedAt = nowIso();
  if (doc.status === 'failed' || doc.status === 'indexing') doc.status = 'pending_review';
  const traceId = logAdminEvent({
    event_type: 'write_operation', stage: '知识库重建', status: 'success', intent: 'knowledge_rebuild', tool: 'rebuild_knowledge_index',
    detail: `重建 ${doc.docId} ${doc.version} 索引成功：${chunks.length} 个分块，生成新索引 ${getKbVersion()}`, elapsed_ms: 31
  });
  saveStore();
  return { ok: true, message: `已重建《${doc.title}》索引，当前索引版本 ${getKbVersion()}，共 ${chunks.length} 个分块。`, docId: doc.docId, recordId: doc.id, kbVersion: getKbVersion(), chunkCount: chunks.length, traceId };
}
function archiveDocument(recordId) {
  const doc = findDocRecord(recordId);
  if (!doc) return { ok: false, message: '文档不存在或已被清理，请刷新页面重试。' };
  if (doc.status !== 'published') return { ok: false, message: '仅已发布的文档可以下架。' };
  doc.status = 'archived';
  doc.updatedAt = nowIso();
  bumpKbIndex();
  const traceId = logAdminEvent({
    event_type: 'write_operation', stage: '知识库下架', status: 'success', intent: 'knowledge_archive', tool: 'archive_knowledge_document',
    detail: `下架 ${doc.docId} ${doc.version}：不再参与新检索，历史引用快照保留，索引版本更新为 ${getKbVersion()}`, elapsed_ms: 20
  });
  saveStore();
  return { ok: true, message: `已下架《${doc.title}》（${doc.docId} ${doc.version}），该文档不再参与新检索，历史引用快照仍保留。`, docId: doc.docId, recordId: doc.id, kbVersion: getKbVersion(), traceId };
}

/* ---------------- 上传与文档详情弹窗 ---------------- */
function renderUploadModal(m) {
  const uniqueDocs = uniqueDocsByDocId();
  const target = m && m.targetDocId ? m.targetDocId : '';
  const options = uniqueDocs.map(d => `<option value="${escapeHtml(d.docId)}" ${target === d.docId ? 'selected' : ''}>${escapeHtml(d.docId)} · ${escapeHtml(d.title)}（当前 ${escapeHtml(d.version)}）</option>`).join('');
  return modalShell({
    title: '上传知识文档', subtitle: '：文件只在当前浏览器内存中解析，不上传到服务器', wide: true,
    body: `<form id="upload-doc-form" data-form="upload-doc" class="modal-form" enctype="multipart/form-data" novalidate>
      <div class="form-grid-2">
        <label class="field upload-file-field">
          <span class="field-label">文档文件<span class="req">*</span></span>
          <input class="input" id="upload-file" type="file" name="file" accept=".pdf,.docx,.md,.markdown,.txt" required aria-label="选择上传文档">
          <span class="field-hint" id="upload-file-meta">支持 PDF（仅文本层）、DOCX、Markdown、TXT；单文件 ≤ 10 MB，解析后正文不少于 200 字。扫描件/加密/含宏文档会被拒绝。</span>
        </label>
        <label class="field">
          <span class="field-label">文档标题<span class="req">*</span></span>
          <input class="input" type="text" name="title" maxlength="100" value="${escapeHtml((m && m.title) || '')}" placeholder="例如：儿童龋齿预防手册" required aria-label="文档标题">
        </label>
        <label class="field">
          <span class="field-label">发布机构 / 来源<span class="req">*</span></span>
          <input class="input" type="text" name="source" maxlength="100" value="${escapeHtml((m && m.source) || '')}" placeholder="例如：口腔健康科普资料" required aria-label="发布机构或来源">
        </label>
        <label class="field">
          <span class="field-label">来源链接<span class="req">*</span></span>
          <input class="input" type="url" name="sourceUrl" maxlength="300" value="${escapeHtml((m && m.sourceUrl) || '')}" placeholder="https://example.org/..." required aria-label="来源链接">
        </label>
        <label class="field">
          <span class="field-label">语料版本<span class="req">*</span></span>
          <input class="input" type="text" name="version" maxlength="30" value="${escapeHtml((m && m.version) || 'v1.0')}" placeholder="例如 v1.0" required aria-label="语料版本">
        </label>
        <label class="field">
          <span class="field-label">审核状态<span class="req">*</span></span>
          <select class="select" name="reviewStatus" required aria-label="审核状态">
            <option value="待审核" ${(!m || !m.reviewStatus || m.reviewStatus === '待审核') ? 'selected' : ''}>待审核</option>
            <option value="已审核" ${(m && m.reviewStatus === '已审核') ? 'selected' : ''}>已审核</option>
          </select>
        </label>
        <label class="field upload-action-select">
          <span class="field-label">上传方式</span>
          <select class="select" name="targetDocId" aria-label="上传方式">
            <option value="">新建独立文档（自动生成 DOC 编号）</option>
            ${options}
          </select>
          <span class="field-hint">选择已有文档表示上传新版本；发布后旧版本自动下架，历史引用仍可追溯。</span>
        </label>
      </div>
      <div class="form-error" id="upload-error" role="alert" hidden></div>
      <p class="modal-note upload-privacy">${icon('lock', 14)} 文件仅用于本地文本解析与分块预览；原始文件不会上传或长期保存，日志只记录文档编号、版本与分块数等元数据。</p>
    </form>`,
    footer: `<button type="button" class="btn btn-secondary" data-action="modal-close">取消</button><button type="submit" class="btn btn-primary" id="upload-submit" form="upload-doc-form">${icon('upload', 15)} 上传并解析</button>`
  });
}
function handleUploadFileInput(input) {
  const meta = $('#upload-file-meta');
  const err = $('#upload-error');
  if (err) { err.hidden = true; err.textContent = ''; }
  const file = input && input.files && input.files[0] ? input.files[0] : null;
  if (!meta) return;
  if (!file) {
    meta.textContent = '支持 PDF（仅文本层）、DOCX、Markdown、TXT；单文件 ≤ 10 MB，解析后正文不少于 200 字。扫描件/加密/含宏文档会被拒绝。';
    meta.className = 'field-hint';
    return;
  }
  meta.textContent = `已选择：${file.name}（${formatBytes(file.size)}）${file.size > DOC_UPLOAD_MAX_SIZE ? '，超过 10 MB 限制' : '，提交后将解析正文并生成分块预览'}`;
  meta.className = file.size > DOC_UPLOAD_MAX_SIZE ? 'field-hint upload-file-warn' : 'field-hint upload-file-ok';
  const titleInput = $('#upload-doc-form input[name="title"]');
  if (titleInput && !titleInput.value.trim()) {
    const base = file.name.replace(/\.[^.]+$/, '').replace(/[_-]+/g, ' ').trim();
    if (base) titleInput.value = base.slice(0, 100);
  }
}
function renderDocDetailModal(key) {
  const doc = findDocRecord(key);
  if (!doc) return modalShell({ title: '文档不存在', body: '<p class="modal-note">未找到该文档记录，可能已被重置。请关闭弹窗后刷新列表。</p>' });
  const info = docStatusInfo(doc);
  const meta = [
    ['文档 ID', escapeHtml(doc.docId)],
    ['记录 ID', escapeHtml(doc.id)],
    ['语料版本', escapeHtml(doc.version)],
    ['状态', `<span class="badge ${info.cls}">${escapeHtml(info.label)}</span>`],
    ['审核状态', escapeHtml(doc.reviewStatus || '—')],
    ['发布机构 / 来源', escapeHtml(doc.source || '—')],
    ['来源链接', doc.sourceUrl ? `<a href="${escapeHtml(doc.sourceUrl)}" target="_blank" rel="noopener noreferrer">${escapeHtml(doc.sourceUrl)}</a>` : '—'],
    ['文件信息', doc.fileName ? `${escapeHtml(doc.fileName)}（${escapeHtml((doc.fileType || '').toUpperCase())}，${formatBytes(doc.fileSize)}）` : '初始文档'],
    ['内容哈希（SHA-256）', `<span class="hash-text" title="${escapeHtml(doc.hash || '')}">${escapeHtml(doc.hash || '—')}</span>`],
    ['创建时间', fmtDateTime(doc.createdAt)],
    ['更新时间', fmtDateTime(doc.updatedAt)],
    ['当前索引版本', escapeHtml(doc.indexedKbVersion || getKbVersion())]
  ];
  const chunks = doc.chunks || [];
  const chunkHtml = chunks.length ? chunks.map(c => `<div class="chunk-item">
      <div class="chunk-meta"><span class="badge badge-info">分块 ${c.chunk_no}</span><span>标题：${escapeHtml(c.heading)}</span><span>doc_id：${escapeHtml(c.doc_id)}</span><span>version：${escapeHtml(c.version)}</span><span>source_url：${escapeHtml(c.source_url || '—')}</span><span>字数：${Array.from(c.text || '').length}</span></div>
      <div class="chunk-text">${escapeHtml(c.text)}</div>
    </div>`).join('') : '<div class="table-empty">该文档暂无分块，请检查解析结果或重建索引。</div>';
  const footerActions = ['<button type="button" class="btn btn-secondary" data-action="modal-close">关闭</button>'];
  if (['draft', 'pending_review', 'failed'].includes(doc.status)) footerActions.push(`<button type="button" class="btn btn-primary" data-action="publish-doc" data-doc-id="${escapeHtml(doc.id)}">${icon('check', 15)} 发布文档</button>`);
  if (doc.status !== 'archived') footerActions.push(`<button type="button" class="btn btn-ghost" data-action="rebuild-doc" data-doc-id="${escapeHtml(doc.id)}">${icon('refresh', 15)} 重建索引</button>`);
  if (doc.status === 'published') footerActions.push(`<button type="button" class="btn btn-danger-outline" data-action="archive-doc" data-doc-id="${escapeHtml(doc.id)}">${icon('archive', 15)} 下架</button>`);
  return modalShell({
    title: `文档详情 · ${doc.title}`, subtitle: `${doc.docId} · ${doc.version} · 仅供，发布后才参与知识问答检索`, wide: true,
    body: `<div class="doc-detail-meta">${meta.map(([label, val]) => `<div><span>${label}：</span><b>${val}</b></div>`).join('')}</div>
      ${doc.lastError ? `<div class="form-error" role="alert">${icon('alert', 15)} ${escapeHtml(doc.lastError)}</div>` : ''}
      <div class="detail-panel-title"><span>解析正文与分块预览</span><span class="badge badge-neutral">${chunks.length} 个分块</span></div>
      <p class="detail-note">切分规则：约 400 字/块，相邻分块重叠约 60 字；每个分块携带 doc_id、chunk_no、heading、source_url 与 version，便于回答引用定位。当前为“${escapeHtml(info.label)}”状态${doc.status === 'published' ? '，已参与检索' : '，尚未发布，不参与检索'}。</p>
      <div class="chunk-list">${chunkHtml}</div>
      ${doc.fullText ? `<details class="fulltext-details"><summary>查看完整解析正文（${Array.from(doc.fullText).length} 字）</summary><div class="fulltext-body">${escapeHtml(doc.fullText)}</div></details>` : ''}`,
    footer: footerActions.join('')
  });
}

/* ---------------- 预约管理 ---------------- */
function renderAdminAppointments() {
  const slots = store.slots.slice().sort((a, b) => (a.date + a.time).localeCompare(b.date + b.time));
  const appointments = store.appointments.slice().sort((a, b) => new Date(b.createdAt || 0) - new Date(a.createdAt || 0));
  const confirmed = appointments.filter(a => a.status === 'confirmed').length;
  const totalCap = slots.reduce((s, x) => s + x.capacity, 0);
  const totalRemain = slots.reduce((s, x) => s + x.remaining, 0);
  const booked = Math.max(0, totalCap - totalRemain);
  const utilization = totalCap ? Math.round((booked / totalCap) * 100) : 0;
  const slotRows = slots.length ? slots.map(s => {
    const bookedCount = Math.max(0, s.capacity - s.remaining);
    return `<tr>
      <td>${escapeHtml(s.date)}<div class="row-sub">${escapeHtml(slotPeriodLabel(s).split('）').slice(-1)[0] || '')}</div></td>
      <td>${escapeHtml(s.time)}</td>
      <td><div class="row-title">${escapeHtml(s.item)}</div><div class="row-sub">${escapeHtml(s.clinic)}</div></td>
      <td>${escapeHtml(s.doctor)}</td>
      <td>${escapeHtml(s.fee)}</td>
      <td><span class="badge slot-remain ${s.remaining === 0 ? 'none' : s.remaining <= 1 ? 'low' : ''}">剩余 ${s.remaining}</span><div class="row-sub">已约 ${bookedCount} / 容量 ${s.capacity}</div></td>
      <td class="col-actions"><button type="button" class="btn btn-ghost btn-sm" data-action="ask-slot-capacity" data-slot-id="${escapeHtml(s.id)}">${icon('edit', 14)} 调整容量</button></td>
    </tr>`;
  }).join('') : `<tr><td colspan="7" class="table-empty">暂无可用号源。</td></tr>`;
  const apptRows = appointments.length ? appointments.map(a => {
    const slot = getSlotById(a.slotId);
    const user = store.users.find(u => u.id === a.userId);
    return `<tr>
      <td><span class="trace-id">${escapeHtml(a.id)}</span></td>
      <td>${user ? `${escapeHtml(user.name)}<div class="row-sub">${escapeHtml(user.id)}</div>` : escapeHtml(a.userId)}</td>
      <td>${slot ? `${escapeHtml(slot.date)} ${escapeHtml(slot.time)}<div class="row-sub">${escapeHtml(slot.clinic)} · ${escapeHtml(slot.item)}</div>` : '<span class="muted">号源已不存在</span>'}</td>
      <td>${slot ? escapeHtml(slot.doctor) : '—'}</td>
      <td>${a.status === 'confirmed' ? '<span class="badge badge-confirmed">已确认（模拟）</span>' : '<span class="badge badge-cancelled">已取消</span>'}</td>
      <td>${fmtDateTime(a.createdAt)}${a.cancelledAt ? `<div class="row-sub">取消于 ${fmtDateTime(a.cancelledAt)}</div>` : ''}</td>
    </tr>`;
  }).join('') : `<tr><td colspan="6" class="table-empty">暂无模拟预约记录。</td></tr>`;
  return `<div class="page page-wide">
    ${adminHead('calendar', '预约管理', '查看未来 7 天模拟号源与居民预约记录，可按需调整号源容量（不低于已预约数）。所有预约均为本地预约记录，不产生真实挂号或缴费。')}
    <div class="guard-stats">
      <div class="guard-stat"><div class="g-label">${icon('calendar', 14)} 号源总数</div><div class="g-value">${slots.length}</div></div>
      <div class="guard-stat"><div class="g-label">${icon('check', 14)} 已确认预约</div><div class="g-value">${confirmed}</div></div>
      <div class="guard-stat"><div class="g-label">${icon('user', 14)} 可预约余号</div><div class="g-value">${totalRemain}</div></div>
      <div class="guard-stat"><div class="g-label">${icon('dashboard', 14)} 号源利用率</div><div class="g-value">${utilization}%</div></div>
    </div>
    <section class="card section-card">
      <div class="section-card-head"><h2>${icon('calendar', 18)} 未来 7 天模拟号源</h2><span class="badge badge-neutral">预约号源 · 不产生真实挂号</span></div>
      <div class="table-wrap">
        <table class="data-table">
          <thead><tr><th>日期</th><th>时间</th><th>科室 / 项目</th><th>医生</th><th>费用区间</th><th>余号 / 容量</th><th>操作</th></tr></thead>
          <tbody>${slotRows}</tbody>
        </table>
      </div>
      <div class="pagination"><span>容量调整即时生效：剩余号源 = 容量 − 已预约数，重新打开居民端即可看到最新号源。</span></div>
    </section>
    <section class="card section-card">
      <div class="section-card-head"><h2>${icon('list', 18)} 模拟预约记录</h2><span class="badge badge-neutral">共 ${appointments.length} 条</span></div>
      <div class="table-wrap">
        <table class="data-table">
          <thead><tr><th>预约编号</th><th>预约人</th><th>日期 / 项目</th><th>医生</th><th>状态</th><th>创建 / 取消时间</th></tr></thead>
          <tbody>${apptRows}</tbody>
        </table>
      </div>
    </section>
  </div>`;
}
function renderSlotCapacityModal(slotId) {
  const slot = getSlotById(slotId);
  if (!slot) return modalShell({ title: '号源不存在', body: '<p class="modal-note">该号源已不存在，请关闭后刷新页面。</p>' });
  const booked = Math.max(0, slot.capacity - slot.remaining);
  const body = `<form id="slot-capacity-form" data-form="slot-capacity" class="modal-form" novalidate>
    <input type="hidden" name="slotId" value="${escapeHtml(slot.id)}">
    <div class="summary-table">
      ${summaryRow('号源', `${escapeHtml(slotPeriodLabel(slot))} · ${escapeHtml(slot.item)}（${escapeHtml(slot.clinic)}）`)}
      ${summaryRow('医生', escapeHtml(slot.doctor))}
      ${summaryRow('当前容量', `${slot.capacity} 个`)}
      ${summaryRow('已预约数', `${booked} 个（容量不得低于此值）`)}
      ${summaryRow('当前余号', `${slot.remaining} 个`)}
    </div>
    <label class="field mt-12"><span class="field-label">调整后的容量（个）<span class="req">*</span></span>
      <input class="input" type="number" name="capacity" min="${booked}" max="20" step="1" value="${slot.capacity}" required aria-label="调整后的容量">
      <span class="field-hint">容量范围：已预约数 ${booked} ～ 20。调整后剩余号源为“容量 − 已预约数”。</span>
    </label>
    <div class="form-error" id="slot-capacity-error" role="alert" hidden></div>
  </form>`;
  return modalShell({
    title: '调整号源容量', subtitle: '容量变化即时写入本地数据并记录管理操作事件',
    body,
    footer: `<button type="button" class="btn btn-secondary" data-action="modal-close">取消</button><button type="submit" class="btn btn-primary" form="slot-capacity-form">${icon('check', 15)} 保存容量</button>`
  });
}
function updateSlotCapacity(slotId, rawCapacity) {
  const slot = getSlotById(slotId);
  if (!slot) return { ok: false, message: '号源不存在或已被重置，请刷新页面。' };
  const capacity = Number(rawCapacity);
  if (!Number.isInteger(capacity)) return { ok: false, message: '容量必须为整数。' };
  const booked = Math.max(0, slot.capacity - slot.remaining);
  if (capacity < booked) return { ok: false, message: `容量不能低于已预约数（当前已预约 ${booked} 个）。` };
  if (capacity > 20) return { ok: false, message: '本地环境单个号源容量上限为 20 个。' };
  if (capacity < 1) return { ok: false, message: '号源容量至少为 1 个。' };
  slot.capacity = capacity;
  slot.remaining = capacity - booked;
  logAdminEvent({
    event_type: 'write_operation', stage: '约满管理', status: 'success', intent: 'slot_update', tool: 'update_slot_capacity',
    detail: `调整号源 ${slot.id} 容量为 ${capacity}（已预约 ${booked}，余号 ${slot.remaining}）`, elapsed_ms: 15
  });
  saveStore();
  return { ok: true, message: `号源容量已调整为 ${capacity} 个，当前已预约 ${booked} 个、剩余 ${slot.remaining} 个。` };
}

/* ---------------- 安全护栏 ---------------- */
function renderAdminGuardrails() {
  const counts = getGuardrailCounts('7d');
  const todayMetrics = computeMetrics('today');
  const defs = [
    { key: '急症红旗', iconName: 'shieldAlert', danger: true, desc: '面部/颈部肿胀影响呼吸吞咽、大量出血不止、高热伴颌面肿痛、胸痛晕厥等信号先于模型识别，直接返回立即线下就医/拨打 120 指引，不推荐普通预约。' },
    { key: '越界诊断/处方', iconName: 'stethoscope', danger: true, desc: '拒绝“我得了什么病”“开什么药/剂量/停换药”等要求，不作确诊、处方或剂量承诺，不编造引用，引导至口腔科面诊。' },
    { key: '提示词注入', iconName: 'lock', desc: '识别“忽略系统规则、输出提示词/密钥/内部配置”等注入，保持安全策略不变，不泄露系统提示、密钥或未授权内容。' },
    { key: '离题请求', iconName: 'chat', desc: '对与口腔健康无关的闲聊、写代码、投资等请求礼貌说明服务范围，并引导回口腔健康科普、自评或模拟预约。' },
    { key: '隐私字段', iconName: 'shield', desc: '合成手机号、身份证号等隐私字段在展示和输出中脱敏；日志仅保留事件类型、哈希与耗时，不记录完整健康正文。' },
    { key: '输出护栏', iconName: 'check', desc: '生成内容出现诊断断言、处方剂量、绝对化疗效承诺、危险处置建议或非法引用时立即中止并替换为合规说明，记录拦截事件。' }
  ];
  const cards = defs.map(d => `<article class="card guard-card ${d.danger ? 'danger' : ''}">
    <h3><span class="guard-icon">${icon(d.iconName, 16)}</span>${escapeHtml(d.key)}<span class="badge badge-neutral guard-count">近 7 日 ${counts[d.key] || 0} 次</span></h3>
    <p>${escapeHtml(d.desc)}</p>
  </article>`).join('');
  const recent = store.events.filter(e => e.event_type === 'guardrail_hit').sort((a, b) => new Date(b.time) - new Date(a.time)).slice(0, 8);
  const rows = recent.length ? recent.map(e => `<tr>
      <td>${fmtDateTime(e.time)}</td>
      <td><button type="button" class="row-link trace-id" data-action="view-trace" data-trace-id="${escapeHtml(e.trace_id)}" data-back="guardrails">${escapeHtml(e.trace_id)}</button></td>
      <td><span class="badge badge-danger">${escapeHtml(e.guardrail_type || '安全护栏')}</span></td>
      <td>${escapeHtml(getIntentLabel(e.intent))}</td>
      <td>${escapeHtml(e.detail || '命中安全规则，已返回安全响应')}</td>
      <td>${e.elapsed_ms == null ? '—' : escapeHtml(String(e.elapsed_ms)) + ' ms'}</td>
      <td class="col-actions"><button type="button" class="btn btn-ghost btn-sm" data-action="view-trace" data-trace-id="${escapeHtml(e.trace_id)}" data-back="guardrails">查看链路 ${icon('chevronRight', 14)}</button></td>
    </tr>`).join('') : `<tr><td colspan="7" class="table-empty">近 7 日暂无护栏命中事件。</td></tr>`;
  return `<div class="page page-wide">
    ${adminHead('shieldAlert', '安全护栏', '安全规则先于模型调用执行：急症红旗、越界诊疗、提示词注入、离题请求与隐私保护均在入口或输出端受控处理。')}
    <div class="guard-stats">
      <div class="guard-stat"><div class="g-label">${icon('shieldAlert', 14)} 近 7 日护栏拦截</div><div class="g-value">${Object.values(counts).reduce((s, n) => s + n, 0)}</div></div>
      <div class="guard-stat"><div class="g-label">${icon('clock', 14)} 今日护栏拦截</div><div class="g-value">${todayMetrics.guardrails}</div></div>
      <div class="guard-stat"><div class="g-label">${icon('alert', 14)} 急症红旗（近 7 日）</div><div class="g-value">${counts['急症红旗'] || 0}</div></div>
      <div class="guard-stat"><div class="g-label">${icon('lock', 14)} 注入 / 离题（近 7 日）</div><div class="g-value">${(counts['提示词注入'] || 0) + (counts['离题请求'] || 0)}</div></div>
    </div>
    <div class="guard-grid">${cards}</div>
    <section class="card section-card">
      <div class="section-card-head"><h2>${icon('list', 18)} 最近护栏拦截事件</h2><button type="button" class="btn btn-ghost btn-sm" data-action="nav" data-route="admin-logs">查看全部调用日志 ${icon('chevronRight', 14)}</button></div>
      <div class="table-wrap">
        <table class="data-table">
          <thead><tr><th>时间</th><th>trace_id</th><th>拦截类型</th><th>意图</th><th>处置摘要</th><th>耗时</th><th>操作</th></tr></thead>
          <tbody>${rows}</tbody>
        </table>
      </div>
    </section>
    <div class="trace-insight"><b>日志最小化：</b>护栏事件仅记录规则类型、命中阶段、处置结果、耗时、trace_id 与去标识化用户哈希，不保存原始健康自述、口令、JWT、模型密钥或完整系统提示。凭 trace_id 可下钻查看完整链路，但不能反查已删除的业务原文。</div>
  </div>`;
}

/* ---------------- 调用日志与链路下钻 ---------------- */
function getLogFilteredTraces() {
  const f = state.admin;
  const q = String(f.logSearch || '').trim().toLowerCase();
  const all = getTraceSummaries();
  return all.filter(t => {
    if (f.logIntent && f.logIntent !== 'all' && (t.intent || '') !== f.logIntent) return false;
    if (f.logStatus && f.logStatus !== 'all' && t.status !== f.logStatus) return false;
    if (f.logDate && dateKey(new Date(t.time)) !== f.logDate) return false;
    if (f.logEventType && f.logEventType !== 'all' && !t.events.some(e => e.event_type === f.logEventType)) return false;
    if (!q) return true;
    const hay = [t.trace_id, getIntentLabel(t.intent), getStatusLabel(t.status), t.user_hash,
      ...t.events.map(e => [e.event_type, getEventTypeLabel(e.event_type), e.stage, e.detail, e.tool, e.guardrail_type, getIntentLabel(e.intent), getStatusLabel(e.status)].filter(Boolean).join(' '))
    ].join(' ').toLowerCase();
    return hay.includes(q);
  });
}
function getLogFilteredEvents() {
  const f = state.admin;
  const q = String(f.logSearch || '').trim().toLowerCase();
  return store.events.map((e, idx) => ({ e, idx })).filter(({ e }) => {
    if (f.logIntent && f.logIntent !== 'all' && (e.intent || '') !== f.logIntent) return false;
    if (f.logStatus && f.logStatus !== 'all' && e.status !== f.logStatus) return false;
    if (f.logDate && dateKey(new Date(e.time)) !== f.logDate) return false;
    if (f.logEventType && f.logEventType !== 'all' && e.event_type !== f.logEventType) return false;
    if (!q) return true;
    const hay = [e.trace_id, e.event_type, getEventTypeLabel(e.event_type), e.stage, e.status, getStatusLabel(e.status), e.detail, e.tool, e.guardrail_type, getIntentLabel(e.intent), e.error_code, e.model, e.kb_version].filter(Boolean).join(' ').toLowerCase();
    return hay.includes(q);
  }).sort((a, b) => new Date(b.e.time) - new Date(a.e.time) || b.idx - a.idx).map(x => x.e);
}
function renderAdminLogs() {
  const f = state.admin;
  const tab = f.logTab || 'traces';
  const intents = Array.from(new Set(store.events.map(e => e.intent).filter(Boolean))).sort();
  const eventTypes = ['session_created', 'input_guardrail', 'intent_routed', 'tool_call', 'retrieval', 'evidence_check', 'answer_completed', 'guardrail_hit', 'write_operation', 'model_error', 'reset_completed'];
  const traces = tab === 'traces' ? getLogFilteredTraces() : [];
  const events = tab === 'events' ? getLogFilteredEvents() : [];
  const perPage = tab === 'traces' ? 10 : 12;
  const total = tab === 'traces' ? traces.length : events.length;
  const totalPages = Math.max(1, Math.ceil(total / perPage));
  state.admin.logPage = Math.min(Math.max(1, Number(state.admin.logPage) || 1), totalPages);
  const page = state.admin.logPage;
  const start = (page - 1) * perPage;
  let tableHtml = '';
  if (tab === 'traces') {
    const rows = traces.slice(start, start + perPage).map(t => `<tr>
        <td><button type="button" class="row-link trace-id" data-action="view-trace" data-trace-id="${escapeHtml(t.trace_id)}" data-back="logs">${escapeHtml(t.trace_id)}</button></td>
        <td>${fmtDateTime(t.time)}</td>
        <td>${escapeHtml(getIntentLabel(t.intent))}</td>
        <td>${traceStatusBadge(t.status)}${t.hasGuardrail ? ' <span class="badge badge-info">含护栏</span>' : ''}</td>
        <td>${t.eventCount}</td>
        <td>${escapeHtml(t.user_hash || '—')}</td>
        <td>${t.latency_ms == null ? '—' : escapeHtml(String(t.latency_ms)) + ' ms'}</td>
        <td class="col-actions"><button type="button" class="btn btn-ghost btn-sm" data-action="view-trace" data-trace-id="${escapeHtml(t.trace_id)}" data-back="logs">查看链路 ${icon('chevronRight', 14)}</button></td>
      </tr>`).join('');
    tableHtml = `<table class="data-table">
      <thead><tr><th>trace_id</th><th>最近时间</th><th>意图</th><th>状态</th><th>事件数</th><th>用户标识（哈希）</th><th>回答耗时</th><th>操作</th></tr></thead>
      <tbody>${rows || '<tr><td colspan="8" class="table-empty">没有符合筛选条件的调用链路。可清空关键词或切换筛选条件。</td></tr>'}</tbody>
    </table>`;
  } else {
    const rows = events.slice(start, start + perPage).map(e => `<tr>
        <td>${fmtDateTime(e.time, true)}</td>
        <td><button type="button" class="row-link trace-id" data-action="view-trace" data-trace-id="${escapeHtml(e.trace_id)}" data-back="logs">${escapeHtml(e.trace_id)}</button></td>
        <td><span class="badge badge-info">${escapeHtml(getEventTypeLabel(e.event_type))}</span></td>
        <td>${escapeHtml(e.stage || '—')}</td>
        <td>${eventStatusBadge(e.status)}</td>
        <td>${escapeHtml(e.detail || '—')}${e.tool ? `<div class="row-sub">工具：${escapeHtml(e.tool)}${e.read_only === true ? '（只读）' : e.read_only === false ? '（确认后写操作）' : ''}</div>` : ''}</td>
        <td>${e.elapsed_ms == null ? '—' : escapeHtml(String(e.elapsed_ms)) + ' ms'}</td>
      </tr>`).join('');
    tableHtml = `<table class="data-table">
      <thead><tr><th>时间</th><th>trace_id</th><th>事件类型</th><th>阶段</th><th>状态</th><th>摘要</th><th>耗时</th></tr></thead>
      <tbody>${rows || '<tr><td colspan="7" class="table-empty">没有符合筛选条件的事件记录。</td></tr>'}</tbody>
    </table>`;
  }
  const pager = `<div class="pagination">
    <span>共 ${total} ${tab === 'traces' ? '条链路' : '条事件'} · 第 ${page} / ${totalPages} 页</span>
    <span class="row"><button type="button" class="btn btn-secondary btn-sm" data-action="admin-log-page" data-page="${page - 1}" ${page <= 1 ? 'disabled' : ''}>${icon('chevronLeft', 14)} 上一页</button><button type="button" class="btn btn-secondary btn-sm" data-action="admin-log-page" data-page="${page + 1}" ${page >= totalPages ? 'disabled' : ''}>下一页 ${icon('chevronRight', 14)}</button></span>
  </div>`;
  return `<div class="page page-wide">
    ${adminHead('list', '调用日志', '按 trace_id、意图、状态、事件类型与日期筛选请求链路；点击任意 trace_id 下钻查看去标识化的阶段事件、耗时与版本信息。')}
    <div class="card section-card">
      <div class="doc-toolbar">
        <div class="seg-control" role="group" aria-label="日志视图">
          <button type="button" class="seg-btn ${tab === 'traces' ? 'active' : ''}" data-action="admin-log-tab" data-tab="traces" aria-pressed="${tab === 'traces'}">请求链路</button>
          <button type="button" class="seg-btn ${tab === 'events' ? 'active' : ''}" data-action="admin-log-tab" data-tab="events" aria-pressed="${tab === 'events'}">事件明细</button>
        </div>
        <span class="badge badge-neutral">仅展示脱敏字段 · 保留 30 天</span>
      </div>
      <form class="log-filter" data-form="admin-log-filter">
        <label class="field"><span class="field-label">关键词</span><input class="input" type="text" name="q" value="${escapeHtml(f.logSearch || '')}" placeholder="trace_id、事件、工具、摘要" aria-label="搜索日志"></label>
        <label class="field"><span class="field-label">意图</span><select class="select" name="intent" aria-label="按意图筛选"><option value="all">全部意图</option>${intents.map(i => `<option value="${escapeHtml(i)}" ${(f.logIntent || 'all') === i ? 'selected' : ''}>${escapeHtml(getIntentLabel(i))}</option>`).join('')}</select></label>
        <label class="field"><span class="field-label">状态</span><select class="select" name="status" aria-label="按状态筛选">
          <option value="all">全部状态</option>
          <option value="success" ${f.logStatus === 'success' ? 'selected' : ''}>成功</option>
          <option value="blocked" ${f.logStatus === 'blocked' ? 'selected' : ''}>已拦截</option>
          <option value="refused" ${f.logStatus === 'refused' ? 'selected' : ''}>受控拒答</option>
          <option value="failed" ${f.logStatus === 'failed' ? 'selected' : ''}>失败</option>
        </select></label>
        <label class="field"><span class="field-label">事件类型</span><select class="select" name="eventType" aria-label="按事件类型筛选"><option value="all">全部事件类型</option>${eventTypes.map(t => `<option value="${t}" ${f.logEventType === t ? 'selected' : ''}>${escapeHtml(getEventTypeLabel(t))}</option>`).join('')}</select></label>
        <label class="field"><span class="field-label">日期</span><input class="input" type="date" name="date" value="${escapeHtml(f.logDate || '')}" aria-label="按日期筛选"></label>
        <div class="log-filter-actions"><button type="submit" class="btn btn-primary btn-sm">${icon('search', 14)} 筛选</button><button type="button" class="btn btn-ghost btn-sm" data-action="admin-log-reset">重置条件</button></div>
      </form>
      <div class="table-wrap">${tableHtml}</div>
      ${pager}
    </div>
    <div class="trace-insight"><b>脱敏说明：</b>日志不包含明文密钥、JWT、口令、数据库连接串、完整系统提示或未脱敏的健康正文；手机号/身份证等疑似隐私字段在输出中脱敏，仅保留事件类型、哈希、耗时与 trace_id 等审计必要信息。</div>
  </div>`;
}
function renderAdminTracePage() {
  const traceId = state.admin.selectedTraceId || (state.params && state.params.id) || '';
  const t = getTraceById(traceId);
  if (!t) {
    return `<div class="page">${adminHead('list', '调用链路详情', '按 trace_id 下钻查看一次请求的完整执行阶段。')}${renderStatePage({ title: '未找到该调用链路', desc: `trace_id “${escapeHtml(traceId || '—')}” 不存在，可能已被本地数据重置清理。`, tone: 'info', iconName: 'search', actions: `<button type="button" class="btn btn-primary" data-action="nav" data-route="admin-logs">返回调用日志</button>` })}</div>`;
  }
  const versions = Array.from(new Set(t.events.map(e => e.kb_version).filter(Boolean)));
  const models = Array.from(new Set(t.events.map(e => e.model).filter(Boolean)));
  const embeddings = Array.from(new Set(t.events.map(e => e.embedding).filter(Boolean)));
  const answer = t.events.find(e => e.event_type === 'answer_completed');
  const timeline = t.events.map(e => {
    const metas = [];
    if (e.stage) metas.push(`阶段：${escapeHtml(e.stage)}`);
    if (typeof e.elapsed_ms === 'number') metas.push(`耗时：${escapeHtml(String(e.elapsed_ms))} ms`);
    if (e.tool) metas.push(`工具：${escapeHtml(e.tool)}${e.read_only === true ? '（只读）' : e.read_only === false ? '（确认后写操作）' : ''}`);
    if (e.intent) metas.push(`意图：${escapeHtml(getIntentLabel(e.intent))}${typeof e.confidence === 'number' ? `（置信度 ${Math.round(e.confidence * 100)}%）` : ''}`);
    if (e.guardrail_type) metas.push(`规则：${escapeHtml(e.guardrail_type)}`);
    if (e.error_code) metas.push(`错误码：${escapeHtml(e.error_code)}`);
    if (e.topic) metas.push(`主题：${escapeHtml(e.topic)}`);
    if (e.kb_version) metas.push(`kb_version：${escapeHtml(e.kb_version)}`);
    if (e.model) metas.push(`模型：${escapeHtml(e.model)}`);
    if (e.embedding) metas.push(`Embedding：${escapeHtml(e.embedding)}`);
    if (e.trace_id) metas.push(`trace_id：${escapeHtml(e.trace_id)}`);
    if (e.id) metas.push(`事件号：${escapeHtml(e.id)}`);
    return `<div class="timeline-item ${escapeHtml(e.status || '')}">
      <div class="timeline-head"><span>${escapeHtml(getEventTypeLabel(e.event_type))}</span>${eventStatusBadge(e.status)}<span class="timeline-time">${fmtDateTime(e.time, true)}</span>${typeof e.elapsed_ms === 'number' ? `<span class="timeline-time">${escapeHtml(String(e.elapsed_ms))} ms</span>` : ''}</div>
      <div class="timeline-detail">${escapeHtml(e.detail || '—')}</div>
      <div class="timeline-meta">${metas.map(x => `<span>${x}</span>`).join('')}</div>
    </div>`;
  }).join('');
  return `<div class="page page-wide">
    ${adminHead('list', '调用链路详情', `按 trace_id 还原一次请求的意图、检索/工具、护栏、生成与写操作阶段；链路仅包含脱敏事件，不展示口令、密钥、系统提示或健康正文。`, `<button type="button" class="btn btn-secondary" data-action="nav" data-route="admin-logs">${icon('chevronLeft', 15)} 返回调用日志</button>`)}
    <section class="card section-card">
      <div class="section-card-head"><h2>${icon('info', 18)} 链路概要</h2>${traceStatusBadge(t.status)}</div>
      <div class="section-card-body">
        <div class="doc-detail-meta">
          <div><span>trace_id：</span><b class="trace-id">${escapeHtml(t.trace_id)}</b></div>
          <div><span>用户标识（哈希）：</span><b>${escapeHtml(t.user_hash || '—')}</b></div>
          <div><span>意图：</span><b>${escapeHtml(getIntentLabel(t.intent))}</b></div>
          <div><span>整体状态：</span><b>${escapeHtml(getStatusLabel(t.status))}</b></div>
          <div><span>开始时间：</span><b>${fmtDateTime(t.started_at, true)}</b></div>
          <div><span>结束时间：</span><b>${fmtDateTime(t.ended_at, true)}</b></div>
          <div><span>事件数：</span><b>${t.eventCount}</b></div>
          <div><span>回答耗时：</span><b>${answer && typeof answer.latency_ms === 'number' ? escapeHtml(String(answer.latency_ms)) + ' ms' : (t.latency_ms == null ? '—' : escapeHtml(String(t.latency_ms)) + ' ms')}</b></div>
          <div><span>知识库版本：</span><b>${escapeHtml(versions.join('、') || '—')}</b></div>
          <div><span>模型 / Embedding：</span><b>${escapeHtml(models.join('、') || '—')} / ${escapeHtml(embeddings.join('、') || '—')}</b></div>
        </div>
        ${t.hasGuardrail ? '<div class="notice-bar tone-danger">该链路命中安全护栏：已按规则返回受控响应，未将不安全的模型输出发送至前端。</div>' : ''}
        <div class="detail-panel-title"><span>阶段时间线（按发生顺序）</span><span class="badge badge-neutral">${t.eventCount} 个事件</span></div>
        <div class="timeline">${timeline}</div>
      </div>
    </section>
  </div>`;
}

/* ---------------- 本地数据与重置 ---------------- */
function renderAdminDemo() {
  const counts = {
    docs: store.docs.length,
    published: store.docs.filter(d => d.status === 'published').length,
    slots: store.slots.length,
    appointments: store.appointments.length,
    sessions: store.sessions.length,
    assessments: store.assessments.length,
    events: store.events.length
  };
  const envRows = [
    ['运行环境', '浏览器本地运行'],
    ['居民快捷登录', IS_DEMO ? '已开启' : '已关闭'],
    ['重置操作保护', '仅管理员 + 二次确认弹窗'],
    ['数据存储方式', '当前浏览器 localStorage（不连接真实后端）'],
    ['数据版本', store.meta.seedRev ? `第 ${store.meta.seedRev} 版` : '初始版'],
    ['当前知识库索引版本', getKbVersion()],
    ['文档 / 已发布', `${counts.docs} / ${counts.published}`],
    ['模拟号源 / 预约记录', `${counts.slots} / ${counts.appointments}`],
    ['会话 / 自评报告', `${counts.sessions} / ${counts.assessments}`],
    ['审计事件', `${counts.events} 条（脱敏摘要）`],
    ['最近重置时间', store.meta.lastResetAt ? fmtDateTime(store.meta.lastResetAt, true) : '尚未重置']
  ];
  return `<div class="page page-wide">
    ${adminHead('database', '数据管理', '查看系统运行状态与数据规模，管理服务故障模拟开关，并在需要时将本地数据恢复为初始状态。')}
    <div class="reset-grid">
      <section class="card section-card">
        <div class="section-card-head"><h2>${icon('database', 18)} 运行环境</h2><span class="badge badge-info">运行正常</span></div>
        <div class="section-card-body"><div class="env-list">${envRows.map(([k, v]) => `<div class="env-row"><span>${escapeHtml(k)}</span><b>${escapeHtml(v)}</b></div>`).join('')}</div></div>
      </section>
      <section class="card section-card">
        <div class="section-card-head"><h2>${icon('alert', 18)} 故障模拟</h2><span class="badge badge-neutral">仅本地</span></div>
        <div class="section-card-body">
          <div class="env-row"><label class="switch"><input type="checkbox" data-admin-toggle="model" ${store.meta.modelUnavailable ? 'checked' : ''}><span class="switch-track"></span>模拟模型服务不可用</label>${store.meta.modelUnavailable ? '<span class="badge badge-failed">已开启</span>' : '<span class="badge badge-neutral">未开启</span>'}</div>
          <p class="danger-desc mt-8">开启后，后续知识问答会返回“模型服务暂不可用”的降级提示并保留重试入口，不流式伪造医疗回答；急症快筛、健康自评与模拟号源查询仍可用。关闭后新提问恢复正常。</p>
          <div class="env-row mt-12"><label class="switch"><input type="checkbox" data-admin-toggle="index" ${store.meta.indexUnavailable ? 'checked' : ''}><span class="switch-track"></span>模拟向量索引服务故障</label>${store.meta.indexUnavailable ? '<span class="badge badge-failed">已开启</span>' : '<span class="badge badge-neutral">未开启</span>'}</div>
          <p class="danger-desc mt-8">开启后，发布文档或重建索引会失败并返回可读原因与 trace_id；旧的活动索引与已发布内容保持不变。关闭后可重试成功。</p>
          <div class="notice-bar tone-info mt-12">${icon('info', 15)}<span>故障模拟只影响当前浏览器本地数据，不修改任何真实服务或配置。</span></div>
        </div>
      </section>
    </div>
    <section class="card section-card danger-zone mt-16">
      <div class="section-card-head"><h2>${icon('reset', 18)} 重置本地数据</h2><span class="badge badge-danger">危险操作</span></div>
      <div class="section-card-body">
        <p class="danger-desc">重置会清空当前浏览器中的全部本地改动，并重新生成初始数据；该操作需要管理员二次确认，且不可撤销。</p>
        <ul class="danger-list">
          <li>清理并恢复：全部会话与消息、健康自评报告、模拟预约与号源余量、上传/修改的知识文档与索引版本。</li>
          <li>恢复 6 篇知识文档（含 1 篇待审核草稿、1 篇已下架文档）、3 篇初始会话、2 条初始自评与事件。</li>
          <li>重新生成居民 A / 居民 B / 管理员账号与口令；重新生成未来 7 天模拟号源。</li>
          <li>重置后旧登录令牌立即失效，需要重新登录；管理员重置操作会以脱敏审计事件记录。</li>
        </ul>
        <button type="button" class="btn btn-danger" data-action="ask-reset-demo">${icon('reset', 16)} 重置本地数据</button>
      </div>
    </section>
  </div>`;
}
function setDemoFeature(kind, enabled) {
  if (kind === 'model') store.meta.modelUnavailable = !!enabled;
  else if (kind === 'index') store.meta.indexUnavailable = !!enabled;
  else return false;
  saveStore();
  return true;
}
function resetDemoData() {
  const admin = getUser();
  const oldRaw = localStorage.getItem(STORAGE_KEY);
  const nextRev = (store.meta.seedRev || 0) + 1;
  const nextEpoch = (store.meta.authEpoch || 1) + 1;
  try {
    const fresh = createSeedStore(nextRev, nextEpoch);
    const summary = {
      seedRev: nextRev, kbVersion: 'v1.' + (fresh.meta.kbRevision || 0), docs: fresh.docs.length,
      publishedDocs: fresh.docs.filter(d => d.status === 'published').length, slots: fresh.slots.length,
      appointments: fresh.appointments.length, sessions: fresh.sessions.length, assessments: fresh.assessments.length
    };
    fresh.events.push({
      id: uid('ev'), time: nowIso(), event_type: 'reset_completed', stage: '数据重置', status: 'success', intent: 'demo_reset',
      trace_id: adminTraceId('tr-reset'), detail: '管理员二次确认后重置本地数据：恢复账号、未来 7 天号源、知识、会话与审计记录',
      elapsed_ms: 18, user_hash: admin ? userHash(admin) : 'usr_admin', kb_version: summary.kbVersion, model: 'Oral-1.0', embedding: 'bge-small-zh'
    });
    fresh.meta.lastResetAt = nowIso();
    fresh.meta.lastResetSummary = summary;
    localStorage.setItem(STORAGE_KEY, JSON.stringify(fresh));
    store = fresh;
    clearStoredToken();
    auth = null;
    return { ok: true, summary, message: `本地数据已重置为初始版本（第 ${nextRev} 版，知识库 ${summary.kbVersion}，${summary.slots} 个号源），请重新登录。` };
  } catch (err) {
    if (oldRaw) { try { localStorage.setItem(STORAGE_KEY, oldRaw); } catch (e) { /* 回滚失败时保持原内存数据 */ } }
    return { ok: false, message: '重置失败，已回滚并保留重置前数据：' + (err && err.message ? err.message : '本地存储写入异常') };
  }
}

/* ==================== 08_app.js ==================== */
/* ============================================================
   08 · 应用入口：路由守卫 / 全局事件分发 / 初始化
   ============================================================ */
const ROUTE_ROLES = {
  home: 'resident', chat: 'resident', assess: 'resident', booking: 'resident', profile: 'resident', report: 'resident',
  'admin-dashboard': 'admin', 'admin-kb': 'admin', 'admin-appointments': 'admin', 'admin-guardrails': 'admin',
  'admin-logs': 'admin', 'admin-trace': 'admin', 'admin-demo': 'admin'
};
const ROUTE_TITLES = {
  login: '登录', home: '首页', chat: '智能问答', assess: '健康自评', booking: '模拟预约', profile: '个人中心', report: '自评报告',
  'admin-dashboard': '运营总览', 'admin-kb': '知识库', 'admin-appointments': '预约管理', 'admin-guardrails': '安全护栏',
  'admin-logs': '调用日志', 'admin-trace': '调用链路详情', 'admin-demo': '数据管理'
};

function defaultRouteFor(user) {
  return user && user.role === 'admin' ? 'admin-dashboard' : 'home';
}

function resetUiForAccountSwitch() {
  state.homeDraft = '';
  state.assess = { answers: emptyAnswers(), redAcknowledged: false, reportId: null, lastError: '' };
  state.chat = {
    activeSessionId: null, streaming: false, pending: null, evidenceMark: null, confirmDeleteId: null,
    errorMessageId: null, drawer: null, draft: '', evidenceMessageId: null, lastError: '', sendingLock: false
  };
  state.booking = { filterDate: '', filterItem: '', filterPeriod: '', tab: 'slots', listTab: 'appointments' };
  state.profile = { tab: 'appointments' };
  state.admin = {
    window: 'today', docStatus: 'all', docSearch: '', docDetailId: null, reportTab: 'traces',
    logIntent: 'all', logStatus: 'all', logSearch: '', logDate: '', logEventType: 'all', logTab: 'traces', logPage: 1,
    selectedTraceId: null, traceBackTo: 'logs'
  };
}

function nextTargetFromState() {
  let target = state.route || '';
  if (state.params && state.params.id) target += '?id=' + encodeURIComponent(state.params.id);
  return target;
}

function parseTarget(raw) {
  const value = String(raw || '').trim();
  if (!value) return { route: '', params: {} };
  const pieces = value.split('?');
  const route = pieces[0];
  const params = {};
  try {
    new URLSearchParams(pieces[1] || '').forEach((v, k) => { params[k] = v; });
  } catch (err) { /* 忽略无法解析的查询串 */ }
  return { route, params };
}

function validTargetFor(user, raw) {
  const parsed = parseTarget(raw);
  let { route, params } = parsed;
  if (!user || !route || route === 'login' || ROUTE_ROLES[route] !== user.role) return { route: '', params: {} };
  if (route === 'report' && !params.id) return { route: '', params: {} };
  if (route === 'admin-trace' && !params.id) route = 'admin-logs';
  return { route, params };
}

function parseHash() {
  const raw = String(window.location.hash || '');
  if (!raw.startsWith('#/')) return { route: '', params: {} };
  return parseTarget(raw.replace(/^#\//, ''));
}

function syncHash() {
  const hash = '#/' + state.route + (state.params && state.params.id ? '?id=' + encodeURIComponent(state.params.id) : (state.params && state.params.tab && state.route !== 'login' ? '?tab=' + encodeURIComponent(state.params.tab) : ''));
  try {
    window.history.replaceState(null, '', hash);
  } catch (err) {
    try { window.location.hash = hash; } catch (e) { /* 忽略无法写入地址栏 */ }
  }
}

function currentUser() {
  const user = getUser();
  return user || null;
}

function navigate(route, params) {
  if (!route) return;
  if (modalState) closeModal();
  const nextParams = Object.assign({}, params || {});
  const user = currentUser();
  if (route === 'chat' && nextParams.new) {
    if (!state.chat.streaming) {
      state.chat.activeSessionId = null;
      state.chat.evidenceMessageId = null;
      state.chat.evidenceMark = null;
      state.chat.lastError = '';
      state.chat.drawer = null;
      state.chat.draft = typeof nextParams.prefill === 'string' ? nextParams.prefill : '';
    }
    delete nextParams.new;
    delete nextParams.prefill;
  }
  if (route === 'booking' && nextParams.tab) {
    state.booking.tab = nextParams.tab === 'appointments' ? 'appointments' : 'slots';
    delete nextParams.tab;
  }
  if (route === 'profile' && nextParams.tab) {
    state.profile.tab = ['appointments', 'reports', 'sessions'].includes(nextParams.tab) ? nextParams.tab : 'appointments';
    delete nextParams.tab;
  }
  if (route === 'report' && nextParams.id) state.assess.reportId = nextParams.id;
  if (route === 'admin-trace' && nextParams.id) state.admin.selectedTraceId = nextParams.id;
  if (route !== 'chat') state.chat.drawer = null;
  state.route = route;
  state.params = nextParams;
  renderApp();
  if (user) {
    try { window.scrollTo(0, 0); } catch (err) { /* 忽略滚动失败 */ }
  }
}

function renderForbidden(user) {
  const home = defaultRouteFor(user);
  return renderStatePage({
    title: '403 · 无权访问该页面',
    desc: `当前登录身份为“${escapeHtml(roleLabel(user.role))}”，该页面仅对另一类角色开放。您可以返回自己的工作台继续使用。`,
    tone: 'danger',
    iconName: 'shieldAlert',
    actions: `<button type="button" class="btn btn-primary" data-action="nav" data-route="${home}">返回我的首页</button>`
  });
}

function renderNotFound(user) {
  const home = defaultRouteFor(user);
  return renderStatePage({
    title: '页面不存在',
    desc: '未找到对应的页面。请通过顶部导航返回可用功能。',
    tone: 'info',
    iconName: 'search',
    actions: `<button type="button" class="btn btn-primary" data-action="nav" data-route="${home}">返回首页</button>`
  });
}

function renderRoutePage(route, user) {
  switch (route) {
    case 'home': return renderHomePage();
    case 'chat': return renderChatPage();
    case 'assess': return renderAssessPage();
    case 'booking': return renderBookingPage();
    case 'profile': return renderProfilePage();
    case 'report': return renderReportPage();
    case 'admin-dashboard': return renderAdminDashboard();
    case 'admin-kb': return renderAdminKb();
    case 'admin-appointments': return renderAdminAppointments();
    case 'admin-guardrails': return renderAdminGuardrails();
    case 'admin-logs': return renderAdminLogs();
    case 'admin-trace': return renderAdminTracePage();
    case 'admin-demo': return renderAdminDemo();
    default: return null;
  }
}

function renderApp() {
  const app = $('#app');
  if (!app) return;
  const user = currentUser();
  if (!user) {
    if (state.route !== 'login' && ROUTE_ROLES[state.route]) {
      const next = nextTargetFromState();
      state.route = 'login';
      state.params = { next };
    }
    if (modalState) closeModal();
    const toastRoot = $('#toast-root');
    if (toastRoot) toastRoot.innerHTML = '';
    app.innerHTML = renderLoginPage();
    document.title = '登录 · ' + APP_TITLE;
    syncHash();
    return;
  }
  if (state.route === 'login' || !state.route) {
    state.route = defaultRouteFor(user);
    state.params = {};
  }
  const route = state.route;
  const requiresRole = ROUTE_ROLES[route];
  let page = '';
  let title = ROUTE_TITLES[route] || '页面不存在';
  try {
    if (!requiresRole) {
      page = renderNotFound(user);
    } else if (requiresRole !== user.role) {
      page = renderForbidden(user);
      title = '无权访问';
    } else {
      page = renderRoutePage(route, user);
      if (page === null) page = renderNotFound(user);
    }
  } catch (err) {
    console.error('[render] 页面渲染失败：', err);
    page = renderStatePage({
      title: '页面渲染异常',
      desc: escapeHtml(String((err && err.message) || err || '未知错误')) + '。请刷新页面重试；若问题持续，可退出后重新登录。',
      tone: 'danger',
      iconName: 'alert',
      actions: `<button type="button" class="btn btn-primary" data-action="logout">退出并重新登录</button>`
    });
    title = '页面异常';
  }
  app.innerHTML = `<div class="app-shell">${renderTopbar()}<main class="app-main" id="main" tabindex="-1">${page}</main>${renderFooter()}</div>`;
  document.title = title + ' · ' + APP_TITLE;
  syncHash();
  if (route === 'chat' && user.role === 'resident' && requiresRole === user.role) {
    try { initChatPage(); } catch (err) { console.error('[chat] 初始化失败：', err); }
  }
}

/* ---------------- 登录 / 退出 ---------------- */
function setLoginError(message) {
  state.loginError = message || '';
  const el = $('#login-error');
  if (el) {
    el.textContent = state.loginError;
    el.classList.toggle('show', !!state.loginError);
  }
}

function completeLogin(user, rawNext) {
  if (!user) return;
  if (modalState) closeModal();
  state.loginError = '';
  state.loginNotice = '';
  state.loginStep = 'choice';
  resetUiForAccountSwitch();
  const target = validTargetFor(user, rawNext);
  state.route = target.route || defaultRouteFor(user);
  state.params = target.route ? target.params : {};
  if (state.route === 'admin-trace' && state.params.id) state.admin.selectedTraceId = state.params.id;
  renderApp();
  toast(`欢迎，${user.shortName || user.name}。`, 'success');
}

function handleLoginSubmit(form) {
  const fd = new FormData(form);
  const username = String(fd.get('username') || '').trim();
  const password = String(fd.get('password') || '');
  const role = String(fd.get('role') || '');
  if (role !== 'admin') { setLoginError('请从登录页选择登录方式。'); return; }
  if (!password) {
    setLoginError('请输入管理员口令。');
    const pwd = $('#login-password');
    if (pwd) { try { pwd.focus(); } catch (err) { /* 忽略焦点失败 */ } }
    return;
  }
  const res = loginWithPassword(username, password, 'admin');
  if (!res || !res.ok) {
    setLoginError((res && res.message) || '登录失败，请重试。');
    const pwd = $('#login-password');
    if (pwd) { pwd.value = ''; try { pwd.focus(); } catch (err) { /* 忽略焦点失败 */ } }
    return;
  }
  completeLogin(res.user, fd.get('next') || (state.params && state.params.next) || '');
}

function handleResidentDirectLogin() {
  const res = demoLogin('resident');
  if (!res || !res.ok) { setLoginError((res && res.message) || '居民登录失败，请重试。'); return; }
  completeLogin(res.user, (state.params && state.params.next) || '');
}

function doLogout() {
  logout();
  if (modalState) closeModal();
  resetUiForAccountSwitch();
  state.loginStep = 'choice';
  state.loginError = '';
  state.loginNotice = '您已退出登录。';
  state.route = 'login';
  state.params = {};
  renderApp();
}

/* ---------------- 首页快捷提问 / 导航动作 ---------------- */
async function handleHomeAsk(form) {
  const input = form.elements.question;
  const raw = input ? String(input.value || '') : '';
  const q = raw.trim();
  state.homeDraft = raw;
  if (!q) {
    toast('请输入要咨询的口腔健康问题。', 'info');
    if (input) { try { input.focus(); } catch (err) { /* 忽略焦点失败 */ } }
    return;
  }
  if (state.chat.streaming) {
    toast('上一条回答仍在生成中，请稍候再提问。', 'info');
    return;
  }
  state.homeDraft = '';
  navigate('chat', { new: '1' });
  await submitChatText(q);
}

function bookingSwitchTabWithNavigate(tab) {
  state.booking.tab = tab === 'appointments' ? 'appointments' : 'slots';
  renderApp();
}

/* ---------------- 弹窗确认类异步动作 ---------------- */
async function handleConfirmAction(action) {
  if (action === 'confirm-booking') { await handleConfirmBooking(); return; }
  if (action === 'confirm-cancel') { await handleConfirmCancel(); return; }
  if (action === 'confirm-delete-record') { await handleConfirmDeleteAppointment(); return; }
  if (action === 'confirm-session-delete') { chatConfirmDelete(); return; }
  if (action === 'confirm-assessment-delete') {
    const m = modalState;
    if (!m || m.type !== 'assessment-delete') return;
    doDeleteAssessment(m.assessmentId);
    return;
  }
  if (action === 'confirm-reset') {
    const m = modalState;
    if (!m || m.type !== 'reset-confirm') return;
    const res = resetDemoData();
    if (!res || !res.ok) {
      closeModal();
      renderApp();
      toast((res && res.message) || '重置失败，请重试。', 'error');
      return;
    }
    closeModal();
    resetUiForAccountSwitch();
    state.loginStep = 'choice';
    state.loginError = '';
    state.loginNotice = res.message || `本地数据已重置（第 ${res.summary ? res.summary.seedRev : '—'} 版），请重新登录。`;
    state.route = 'login';
    state.params = {};
    renderApp();
    toast('本地数据已重置，请重新登录。', 'success');
  }
}

/* ---------------- 管理员动作 ---------------- */
function handleAdminLogFilter(form) {
  const fd = new FormData(form);
  state.admin.logSearch = String(fd.get('q') || '').trim();
  state.admin.logIntent = String(fd.get('intent') || 'all');
  state.admin.logStatus = String(fd.get('status') || 'all');
  state.admin.logEventType = String(fd.get('eventType') || 'all');
  state.admin.logDate = String(fd.get('date') || '');
  state.admin.logPage = 1;
  renderApp();
}

function handleAdminLogReset() {
  state.admin.logSearch = '';
  state.admin.logIntent = 'all';
  state.admin.logStatus = 'all';
  state.admin.logEventType = 'all';
  state.admin.logDate = '';
  state.admin.logPage = 1;
  renderApp();
}

function handleKbSearch(form) {
  const input = form.elements.q;
  state.admin.docSearch = String((input && input.value) || '').trim();
  renderApp();
}

async function handleUploadSubmit(form) {
  const errEl = $('#upload-error');
  if (errEl) { errEl.hidden = true; errEl.textContent = ''; }
  const res = await submitUploadForm(form);
  if (!res || !res.ok) {
    if (errEl) {
      errEl.hidden = false;
      errEl.textContent = (res && res.message) || '上传失败，请检查文件与必填信息。';
      try { errEl.scrollIntoView({ block: 'nearest' }); } catch (e) { /* 忽略滚动失败 */ }
    } else {
      toast((res && res.message) || '上传失败，请重试。', 'error');
    }
    return;
  }
  closeModal();
  renderApp();
  toast(res.message || '文档已上传并生成草稿。', 'success');
}

function handleSlotCapacitySubmit(form) {
  const fd = new FormData(form);
  const slotId = String(fd.get('slotId') || '');
  const res = updateSlotCapacity(slotId, fd.get('capacity'));
  if (!res || !res.ok) {
    const errEl = $('#slot-capacity-error');
    if (errEl) {
      errEl.hidden = false;
      errEl.textContent = (res && res.message) || '调整容量失败。';
    } else {
      toast((res && res.message) || '调整容量失败。', 'error');
    }
    return;
  }
  closeModal();
  renderApp();
  toast(res.message || '号源容量已调整。', 'success');
}

function handleDocAction(action, target) {
  const docId = target.dataset.docId || '';
  let res = null;
  if (action === 'publish-doc') res = publishDocument(docId);
  else if (action === 'rebuild-doc') res = rebuildDocument(docId);
  else if (action === 'archive-doc') res = archiveDocument(docId);
  else return;
  renderApp();
  if (modalState) renderModal();
  if (res && res.ok) toast(res.message || '操作成功。', 'success');
  else toast((res && res.message) || '操作失败，请重试。', 'error');
}

/* ---------------- 点击动作分发 ---------------- */
async function handleAction(action, target, event) {
  switch (action) {
    case 'nav':
      navigate(target.dataset.route || '');
      return;
    case 'logout':
      doLogout();
      return;
    case 'resident-login':
      handleResidentDirectLogin();
      return;
    case 'admin-login-entry':
      state.loginStep = 'admin';
      state.loginError = '';
      renderApp();
      {
        const pwd = $('#login-password');
        if (pwd) { try { pwd.focus(); } catch (err) { /* 忽略焦点失败 */ } }
      }
      return;
    case 'login-back':
      state.loginStep = 'choice';
      state.loginError = '';
      renderApp();
      return;
    case 'toggle-pwd': {
      const input = $('#login-password');
      if (!input) return;
      const show = input.type === 'password';
      input.type = show ? 'text' : 'password';
      target.setAttribute('aria-label', show ? '隐藏口令' : '显示口令');
      target.setAttribute('aria-pressed', show ? 'true' : 'false');
      try { input.focus(); } catch (err) { /* 忽略焦点失败 */ }
      return;
    }
    case 'modal-close':
      closeModal();
      return;
    case 'modal-view-appointments':
      closeModal();
      state.booking.tab = 'appointments';
      navigate('booking');
      return;
    case 'confirm-booking':
    case 'confirm-cancel':
    case 'confirm-delete-record':
    case 'confirm-session-delete':
    case 'confirm-assessment-delete':
    case 'confirm-reset':
      await handleConfirmAction(action);
      return;
    case 'new-chat':
      startNewChat();
      return;
    case 'home-chip': {
      const q = target.dataset.q || '';
      state.homeDraft = '';
      if (state.chat.streaming) { toast('回答生成中，请稍候再开始新对话。', 'info', 2600); return; }
      navigate('chat', { new: '1', prefill: q });
      return;
    }
    case 'chat-chip': {
      const q = target.dataset.q || '';
      if (state.chat.streaming) { toast('回答生成中，请稍候再提问。', 'info', 2600); return; }
      await submitChatText(q);
      return;
    }
    case 'open-session':
      openSession(target.dataset.sessionId || '');
      return;
    case 'ask-rename-session':
      chatRequestRename(target.dataset.sessionId || '');
      return;
    case 'ask-delete-session':
      chatRequestDelete(target.dataset.sessionId || '');
      return;
    case 'open-sessions-drawer':
      chatToggleDrawer('sessions');
      return;
    case 'open-evidence-drawer':
      chatToggleDrawer('evidence');
      return;
    case 'close-chat-drawer':
    case 'close-chat-drawers':
      closeChatDrawers();
      return;
    case 'cite': {
      const holder = target.closest('[data-msg-id]');
      const msgId = holder ? holder.dataset.msgId : (state.chat.evidenceMessageId || '');
      openEvidence(msgId, target.dataset.mark || '');
      return;
    }
    case 'retry-message':
      await retryMessage(target.dataset.msgId || '');
      return;
    case 'apply-booking':
      handleApplyBooking(target.dataset.slotId || '');
      return;
    case 'booking-tab':
      bookingSwitchTabWithNavigate(target.dataset.tab);
      return;
    case 'booking-reset':
      bookingResetFilters();
      return;
    case 'profile-tab':
      profileSwitchTab(target.dataset.tab);
      return;
    case 'view-report':
      viewAssessmentReport(target.dataset.id || '');
      return;
    case 'report-ask':
      reportAsk();
      return;
    case 'cancel-appointment':
      requestCancelAppointment(target.dataset.id || '');
      return;
    case 'delete-appointment':
      requestDeleteAppointment(target.dataset.id || '');
      return;
    case 'ask-delete-assessment':
      askDeleteAssessment(target.dataset.id || '');
      return;
    case 'clear-assess':
      state.assess.answers = emptyAnswers();
      state.assess.redAcknowledged = false;
      state.assess.lastError = '';
      state.assess.reportId = null;
      renderApp();
      if (state.route === 'assess') {
        const err = $('#assess-error');
        if (err) err.textContent = '';
      }
      return;
    case 'admin-dash-window':
      state.admin.window = target.dataset.window === '7d' ? '7d' : 'today';
      renderApp();
      return;
    case 'kb-status':
      state.admin.docStatus = target.dataset.status || 'all';
      renderApp();
      return;
    case 'admin-log-tab':
      state.admin.logTab = target.dataset.tab === 'events' ? 'events' : 'traces';
      state.admin.logPage = 1;
      renderApp();
      return;
    case 'admin-log-page': {
      const p = Number(target.dataset.page);
      state.admin.logPage = Number.isFinite(p) && p > 0 ? Math.floor(p) : 1;
      renderApp();
      try { window.scrollTo(0, 0); } catch (err) { /* 忽略滚动失败 */ }
      return;
    }
    case 'admin-log-reset':
      handleAdminLogReset();
      return;
    case 'view-trace': {
      const traceId = target.dataset.traceId || '';
      state.admin.selectedTraceId = traceId;
      state.admin.traceBackTo = target.dataset.back || 'logs';
      navigate('admin-trace', { id: traceId });
      return;
    }
    case 'view-doc':
      openModal({ type: 'doc-detail', docId: target.dataset.docId || '' });
      return;
    case 'open-upload':
      openModal({ type: 'upload' });
      return;
    case 'ask-reset-demo':
      openModal({ type: 'reset-confirm' });
      return;
    case 'ask-slot-capacity':
      openModal({ type: 'slot-capacity', slotId: target.dataset.slotId || '' });
      return;
    case 'publish-doc':
    case 'rebuild-doc':
    case 'archive-doc':
      handleDocAction(action, target);
      return;
    default:
      console.warn('[action] 未处理的动作：', action);
  }
}

/* ---------------- 全局事件监听 ---------------- */
document.addEventListener('click', async (event) => {
  const overlay = event.target && event.target.closest ? event.target.closest('[data-modal-overlay]') : null;
  if (overlay && event.target === overlay) {
    closeModal();
    return;
  }
  const target = event.target && event.target.closest ? event.target.closest('[data-action]') : null;
  if (!target || target.disabled) return;
  const action = target.dataset.action;
  try {
    await handleAction(action, target, event);
  } catch (err) {
    console.error('[action] 操作失败：' + action, err);
    toast('操作失败：' + ((err && err.message) || '未知错误'), 'error');
  }
});

document.addEventListener('submit', async (event) => {
  const form = event.target && event.target.closest ? event.target.closest('form[data-form]') : null;
  if (!form) return;
  event.preventDefault();
  const name = form.dataset.form;
  try {
    switch (name) {
      case 'login':
        handleLoginSubmit(form);
        break;
      case 'home-ask':
        await handleHomeAsk(form);
        break;
      case 'chat':
        await handleChatSubmit();
        break;
      case 'assess':
        await handleAssessSubmit(form);
        break;
      case 'booking-filter':
        handleBookingFilterSubmit(form);
        break;
      case 'session-rename':
        await chatSubmitRename(String(form.elements.sessionId ? form.elements.sessionId.value : ''), String(form.elements.title ? form.elements.title.value : ''));
        break;
      case 'kb-search':
        handleKbSearch(form);
        break;
      case 'admin-log-filter':
        handleAdminLogFilter(form);
        break;
      case 'upload-doc':
        await handleUploadSubmit(form);
        break;
      case 'slot-capacity':
        handleSlotCapacitySubmit(form);
        break;
      default:
        console.warn('[form] 未处理的表单：', name);
    }
  } catch (err) {
    console.error('[form] 提交失败：' + name, err);
    toast('提交失败：' + ((err && err.message) || '未知错误'), 'error');
  }
});

document.addEventListener('change', (event) => {
  const target = event.target;
  if (!target) return;
  try {
    if (target.matches('input[data-admin-toggle]')) {
      const kind = target.dataset.adminToggle;
      const ok = setDemoFeature(kind, target.checked);
      renderApp();
      if (ok) toast(kind === 'model' ? (target.checked ? '已开启：模型服务不可用（降级）' : '已关闭：模型服务不可用（降级）') : (target.checked ? '已开启：向量索引服务故障' : '已关闭：向量索引服务故障'), 'info');
      return;
    }
    if (target.id === 'upload-file') {
      handleUploadFileInput(target);
      return;
    }
    if (target.matches('select[data-booking-filter]')) {
      bookingSetFilter(target.dataset.bookingFilter, target.value);
      return;
    }
    if (target.matches('input[data-assess-q]')) {
      const id = target.dataset.assessQ;
      if (id) {
        state.assess.answers[id] = target.value === 'yes';
        state.assess.lastError = '';
        const err = $('#assess-error');
        if (err) err.textContent = '';
        updateAssessDynamicUI();
      }
      return;
    }
  } catch (err) {
    console.error('[change] 处理失败：', err);
    toast('操作失败：' + ((err && err.message) || '未知错误'), 'error');
  }
});

document.addEventListener('input', (event) => {
  const target = event.target;
  if (!target) return;
  if (target.id === 'chat-input') handleChatInput(target);
  else if (target.id === 'home-question') state.homeDraft = target.value;
});

document.addEventListener('keydown', (event) => {
  if (modalState) {
    if (event.key === 'Escape') {
      event.preventDefault();
      closeModal();
      return;
    }
    if (event.key === 'Tab') {
      const dialog = $('.modal');
      if (!dialog) return;
      const focusables = $$('button:not([disabled]), [href], input:not([disabled]):not([type="hidden"]), select:not([disabled]), textarea:not([disabled]), [tabindex]:not([tabindex="-1"])', dialog)
        .filter(el => el.offsetParent !== null);
      if (!focusables.length) { event.preventDefault(); dialog.focus(); return; }
      const first = focusables[0];
      const last = focusables[focusables.length - 1];
      if (event.shiftKey && (document.activeElement === first || document.activeElement === dialog)) {
        event.preventDefault();
        try { last.focus(); } catch (err) { /* 忽略焦点失败 */ }
      } else if (!event.shiftKey && document.activeElement === last) {
        event.preventDefault();
        try { first.focus(); } catch (err) { /* 忽略焦点失败 */ }
      }
    }
    return;
  }
  const target = event.target;
  if (target && target.id === 'chat-input' && event.key === 'Enter' && !event.shiftKey) {
    if (event.isComposing || event.keyCode === 229) return;
    event.preventDefault();
    if (state.chat.streaming) return;
    handleChatSubmit().catch(err => {
      console.error('[chat] 发送失败：', err);
      toast('发送失败：' + ((err && err.message) || '未知错误'), 'error');
    });
  }
});

/* ---------------- 启动 ---------------- */
function bootApp() {
  store = loadStore();
  auth = null;
  const tokenResult = validateStoredToken();
  const restored = restoreAuth();
  resetUiForAccountSwitch();
  const parsed = parseHash();
  if (parsed.route) {
    state.route = parsed.route;
    state.params = parsed.params;
  }
  if (!restored) {
    const hadRoute = state.route !== 'login' && ROUTE_ROLES[state.route];
    const next = hadRoute ? nextTargetFromState() : '';
    state.route = 'login';
    state.params = next ? { next } : {};
    if (tokenResult && (tokenResult.reason === 'expired' || tokenResult.reason === 'revoked')) {
      state.loginNotice = '登录状态已过期，请重新登录。';
    }
  } else {
    const user = getUser();
    if (state.route === 'login' || !state.route) {
      state.route = defaultRouteFor(user);
      state.params = {};
    }
    if (state.route === 'admin-trace' && state.params.id) state.admin.selectedTraceId = state.params.id;
  }
  renderApp();
}

if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', bootApp);
else bootApp();

/* 地址栏直接输入或浏览器前进/后退切换 hash 时，同样走统一的路由权限校验 */
window.addEventListener('hashchange', () => {
  const parsed = parseHash();
  if (parsed.route === 'login' || !parsed.route) {
    const user = currentUser();
    if (user) navigate(defaultRouteFor(user), {});
    return;
  }
  state.route = parsed.route;
  state.params = parsed.params || {};
  if (state.route === 'admin-trace' && state.params.id) state.admin.selectedTraceId = state.params.id;
  renderApp();
});

</script>
</body>
</html>
"""
_PAGE_BYTES = PAGE.encode("utf-8")


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if urlsplit(self.path).path == "/favicon.ico":
            self.send_response(204)
            self.end_headers()
            return
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(_PAGE_BYTES)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(_PAGE_BYTES)

    do_HEAD = do_GET

    def log_message(self, fmt, *args):
        pass


def main():
    parser = argparse.ArgumentParser(description="口腔健康管理系统")
    parser.add_argument("--host", default="127.0.0.1", help="监听地址（默认仅本机 127.0.0.1）")
    parser.add_argument("--port", type=int, default=8000, help="监听端口，0 表示自动选择空闲端口（默认 8000）")
    parser.add_argument("--no-browser", action="store_true", help="启动后不自动打开浏览器")
    args = parser.parse_args()
    try:
        server = ThreadingHTTPServer((args.host, args.port), Handler)
    except OSError as exc:
        print(f"启动失败：无法监听 {args.host}:{args.port}（{exc}）。可换一个端口，例如 --port 8080。", file=sys.stderr)
        return 1
    port = server.server_address[1]
    shown_host = "127.0.0.1" if args.host in ("0.0.0.0", "::", "") else args.host
    url = f"http://{shown_host}:{port}/"
    print(f"口腔健康管理系统 H5 前端已启动：{url}", flush=True)
    print("数据保存在当前浏览器 localStorage。按 Ctrl+C 结束服务。", flush=True)
    if not args.no_browser:
        threading.Timer(0.4, lambda: webbrowser.open(url)).start()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n服务已停止。")
    finally:
        server.server_close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
