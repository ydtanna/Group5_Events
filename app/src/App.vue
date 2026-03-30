<script setup>
import { RouterLink, RouterView } from 'vue-router'
</script>

<template>
  <div id="app-container">
    <nav class="navbar">
      <div class="navbar__brand">Event Manager</div>
      <div class="navbar__links">
        <RouterLink to="/" class="navbar__link">Dashboard</RouterLink>
        <RouterLink to="/events" class="navbar__link">Events</RouterLink>
        <RouterLink to="/members" class="navbar__link">Members</RouterLink>
      </div>
    </nav>
    <main class="main-content">
      <RouterView />
    </main>
  </div>
</template>
