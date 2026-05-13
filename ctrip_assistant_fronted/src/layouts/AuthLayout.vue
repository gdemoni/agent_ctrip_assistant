<template>
  <div class="auth-layout">
    <div class="auth-layout__glow auth-layout__glow--left"></div>
    <div class="auth-layout__glow auth-layout__glow--right"></div>

    <div class="auth-layout__content">
      <section class="auth-layout__brand">
        <span class="auth-layout__badge">AI TRAVEL ASSISTANT</span>
        <h1 class="auth-layout__title">更智能的旅行工作台</h1>
        <p class="auth-layout__desc">
          用自然语言完成航班、酒店、租车与旅行推荐，在多轮会话里保持上下文，并在关键动作前完成确认。
        </p>
        <div class="auth-layout__highlights">
          <div class="auth-layout__highlight">
            <strong>上下文连续</strong>
            <span>自动维护 thread_id，连续完成多轮旅游会话。</span>
          </div>
          <div class="auth-layout__highlight">
            <strong>关键操作确认</strong>
            <span>敏感执行前先确认，避免误操作。</span>
          </div>
          <div class="auth-layout__highlight">
            <strong>工作台体验</strong>
            <span>统一管理会话、消息和当前 passenger_id。</span>
          </div>
        </div>
      </section>

      <div class="auth-layout__panel">
        <router-view />
      </div>
    </div>
  </div>
</template>
