import { createStore } from 'vuex'

export default createStore({
  strict: true,

  state: {
    token: localStorage.getItem('token') || "no_token_flag",
    showDialogWindowType: '',
    dialogComponentsProps: {}
  },

  mutations: {
    setToken(state, value) {
      state.token = value;
      localStorage.setItem("token", state.token);
    },
    setShowDialogWindowType(state, value) {
      state.showDialogWindowType = value;
    },
    setDialogComponentsProps(state, value) {
      state.dialogComponentsProps = value;
    },
  }
})