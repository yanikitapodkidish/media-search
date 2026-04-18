<template>
  <div class="app">
    <NavBar class="navbar"></NavBar>
    <router-view></router-view>
  </div>
</template>

<script>
import NavBar from "@/components/NavBar"

export default {
  components: {
    NavBar
  }
}
</script>

<style>
* {
  margin: 0;
  font-family: Inter, sans-serif, serif;
}

.app {
  min-width: 1300px;
  height: 100vh;
  display: flex;
  flex-flow: column;
}
</style>
