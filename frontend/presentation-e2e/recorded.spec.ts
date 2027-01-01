import {expect,test} from "@playwright/test";

test("static recorded demo works without API or inference requests",async ({page})=>{
  const apiRequests:string[]=[];
  page.on("request",request=>{if(new URL(request.url()).pathname.includes("/api/"))apiRequests.push(request.url());});
  await page.goto("/");
  await expect(page.getByText("RECORDED PUBLIC DEMO",{exact:true})).toBeVisible();
  await expect(page.getByRole("status")).toContainText("offline");
  await expect(page.getByRole("button",{name:"Run inference",exact:true})).toHaveCount(0);
  for(const name of ["Imaging Studies","AI Inference","Streaming Operations","Infrastructure","Historical Analytics","Recorded Evidence","Overview"]){
    await page.getByRole("button",{name,exact:true}).click();
    await expect(page.getByRole("heading",{name,exact:true})).toBeVisible();
    if(name==="Imaging Studies"){
      await page.getByRole("button",{name:"Recorded synthetic CI result",exact:true}).click();
      await expect(page.getByRole("heading",{name:"Recorded Fluss current state"})).toBeVisible();
      await expect(page.getByText(/Experimental Pneumonia score/)).toBeVisible();
    }
  }
  expect(apiRequests).toEqual([]);
});
