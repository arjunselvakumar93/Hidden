import {expect, test} from "@playwright/test";

test("local presentation runs real inference, filters history and labels simulated stages", async ({page}) => {
  await page.goto("/");
  await expect(page.getByText("LOCAL PRESENTATION", {exact:true})).toBeVisible();
  await page.getByLabel("Approved sample", {exact:true}).selectOption("synthetic-2");
  await expect(page.getByAltText("Selected X-ray preview")).toBeVisible();
  await page.getByRole("button",{name:"Run inference",exact:true}).click();
  await expect(page.getByText("Inference complete",{exact:true})).toBeVisible({timeout:180000});
  await expect(page.getByText(/Experimental Pneumonia score:/)).toBeVisible();
  await expect(page.getByText("Simulated distributed stage",{exact:true}).first()).toBeVisible();
  if (process.env.HIDDEN_REQUIRE_RASTER === "1") {
    const png = await page.evaluate(()=>{
      const canvas=document.createElement("canvas");canvas.width=canvas.height=64;
      const ctx=canvas.getContext("2d")!;const gradient=ctx.createLinearGradient(0,0,64,64);
      gradient.addColorStop(0,"#000");gradient.addColorStop(1,"#fff");
      ctx.fillStyle=gradient;ctx.fillRect(0,0,64,64);return canvas.toDataURL("image/png").split(",")[1];
    });
    await expect(page.getByRole("button",{name:"Run inference",exact:true})).toBeEnabled({timeout:10000});
    await page.getByLabel("Or choose an approved local DICOM, PNG or JPEG").setInputFiles({name:"synthetic.png",mimeType:"image/png",buffer:Buffer.from(png,"base64")});
    await page.getByRole("checkbox").check();
    await page.getByRole("button",{name:"Run inference",exact:true}).click();
    await expect(page.getByText("Inference complete",{exact:true})).toBeVisible({timeout:180000});
    await expect(page.getByText(/Experimental Pneumonia score:/)).toBeVisible();
  }
  await page.getByRole("button",{name:"Imaging Studies",exact:true}).click();
  await page.getByLabel("Filter studies").fill("Synthetic fixture 2");
  await page.getByRole("button",{name:"Synthetic fixture 2",exact:true}).first().click();
  await expect(page.getByRole("heading",{name:"Local current state (Fluss simulated)"})).toBeVisible();
  await expect(page.getByText(/inference\.completed at/)).toBeVisible();
  await page.getByRole("button",{name:"AI Inference",exact:true}).click();
  await expect(page.getByText("Pneumonia",{exact:true}).first()).toBeVisible();
  await page.getByRole("button",{name:"Streaming Operations",exact:true}).click();
  await expect(page.getByText("Kafka is offline; distributed stages are simulated locally.")).toBeVisible();
  await page.getByRole("button",{name:"Infrastructure",exact:true}).click();
  await expect(page.getByText(/Offline; simulated stage/).first()).toBeVisible();
  await page.getByRole("button",{name:"Historical Analytics",exact:true}).click();
  await expect(page.getByText("SQLite studies",{exact:true})).toBeVisible();
  await page.getByRole("button",{name:"Recorded Evidence",exact:true}).click();
  await expect(page.getByRole("heading",{name:"Verified full-stack evidence"})).toBeVisible();
  await page.getByRole("button",{name:"Light mode"}).click();
  await page.setViewportSize({width:390,height:844});
  await page.getByRole("button",{name:"Overview",exact:true}).click();
  expect(await page.evaluate(()=>document.documentElement.scrollWidth <= window.innerWidth)).toBeTruthy();
});
