import { createApp } from 'vue'
import { createPinia } from 'pinia'
import 'vant/lib/index.css'
import { Button, Popup, Tabs, Tab, Icon } from 'vant'
import VNetworkGraph from "v-network-graph"
import "v-network-graph/lib/style.css"
import './style.css'
import App from './App.vue'

const app = createApp(App)

app.use(createPinia())
app.use(Button)
app.use(Popup)
app.use(Tabs)
app.use(Tab)
app.use(Icon)
app.use(VNetworkGraph)

app.mount('#app')
