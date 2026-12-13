from pathlib import Path
import re,subprocess,shutil
from PIL import Image
shader=Path('map.comp')
shader.write_text(shader.read_text(encoding='utf-8-sig'),encoding='ascii')
compiler=shutil.which('glslangValidator') or r'D:\Android\emulator\lib64\vulkan\glslangValidator.exe'
subprocess.run([compiler,'-V',str(shader),'-o','map.spv'],check=True)
img=Image.open('cities.png').getchannel('A')
with open('cities.bin','wb') as f:
 for n in (4096,2048,1024,512):
    f.write(img.resize((n,n),Image.Resampling.BOX).tobytes())
with open('vulkan.def','w') as f:
 f.write('LIBRARY vulkan-1.dll\nEXPORTS\n')
 for name in sorted(set(re.findall(r'\b(vk[A-Z]\w*)\(',Path('compute.cpp').read_text(encoding='utf-8-sig')))):f.write(name+'\n')

