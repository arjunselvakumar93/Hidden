import {defineConfig} from "@playwright/test";
export default defineConfig({
  testDir:"./presentation-e2e",
  timeout:240000,
  workers:1,
  use:{channel:process.platform==="win32"?"msedge":undefined,viewport:{width:1440,height:900}},
  projects:[
    {name:"local",testMatch:"local.spec.ts",use:{baseURL:process.env.HIDDEN_PRESENTATION_URL??"http://127.0.0.1:8765"}},
    {name:"recorded",testMatch:"recorded.spec.ts",use:{baseURL:process.env.HIDDEN_RECORDED_URL??"http://127.0.0.1:8770"}},
  ],
  outputDir:"../artifacts/presentation-playwright",
});
