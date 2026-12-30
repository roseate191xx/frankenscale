# The AI models

Each model's licence was read, and its file checked, on 30 December 2026.

## Included

| In the app | What it is | Licence | How it was checked |
| --- | --- | --- | --- |
| Standard (`upscayl-standard-4x`) | [Real-ESRGAN](https://github.com/xinntao/Real-ESRGAN) `realesrgan-x4plus`, © 2021 Xintao Wang | [BSD 3-Clause](https://github.com/xinntao/Real-ESRGAN/blob/master/LICENSE) | Identical to the file in Real-ESRGAN's own release v0.2.5.0 |
| Digital Art (`digital-art-4x`) | Real-ESRGAN `realesrgan-x4plus-anime`, © 2021 Xintao Wang | BSD 3-Clause | Identical to the file in Real-ESRGAN's own release v0.2.5.0 |
| Lite (`upscayl-lite-4x`) | Real-ESRGAN `realesr-general-x4v3`, © 2021 Xintao Wang | BSD 3-Clause | Weights compared with Real-ESRGAN's `realesr-general-x4v3.pth`: a sample from each of its 33 large weight blocks was found, converted to half precision |
| High Fidelity (`high-fidelity-4x`) | [4xHFA2k](https://github.com/Phhofm/models/tree/main/4xHFA2k) by Philip Hofmann (Phhofm, "helaman") | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), stated on that page | Weights compared with the author's `4xHFA2k.pth`: a sample from each of its 349 large weight blocks was found, converted to half precision |

The Upscayl team converted the last two for its engine and renamed all of them. Upscayl 2.15.0 ships 4xHFA2k as `hfa2k-4x`; it is renamed here, without changing its content. `models.sha256` pins the exact files.

## Left out

Upscayl also comes with these three. Their licence, [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/), does not allow commercial use, so they are not in these packages:

- Remacri, by Foolhardy ([listing](https://openmodeldb.info/models/4x-Remacri))
- UltraSharp, by Kim2091 ([listing](https://openmodeldb.info/models/4x-UltraSharp))
- UltraMix Balanced, by Kim2091. Upscayl marks it as non-commercial.

If their terms suit you, get them yourself and choose their folder under Settings, "Add custom models".

## Sample pictures

The before and after pictures in the model list were made for this build. The bird is NASA's photo [KSC-2009-2851](https://images.nasa.gov/details/KSC-2009-2851), a roseate spoonbill at Kennedy Space Center. Credit: NASA, which does not endorse this project. The drawing is this project's own icon.
