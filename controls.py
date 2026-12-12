"""Isaac Sim panel. Draw Hangul with the installed Windows font for Kit builds with Latin-only glyphs."""
from functools import lru_cache
import time
import omni.ui as ui
from PIL import Image, ImageDraw, ImageFont
from scene import CAMERA, HERE

STAGES = {'infeed':'입고', 'transfer':'랙 이송', 'lifting':'크레인 상승', 'stored':'적치 대기',
          'retrieval':'불출', 'outfeed':'출고 이송', 'shipping':'도크 인계'}
VIEWS = {'Overview':'전체', 'Infeed':'입고장', 'Racks':'보관 랙', 'Docks':'출하장', 'Top':'평면', 'Follow':'화물 추적',
         'Tour':'30초 순회', 'Free':'자유 시점'}
ROWS = [('Overview','Top'),('Infeed','Racks'),('Docks','Follow'),('Tour','Speed'),('Pause','Jam'),('Reset','Exit')]


@lru_cache(None)
def font(size):
    return ImageFont.truetype('malgunbd.ttf', size)


def send(provider, image):
    provider.set_bytes_data(list(image.tobytes()),list(image.size))


class Panel:
    def __init__(self, op, viewport):
        self.op, self.viewport = op, viewport
        self.done = False
        self.last = 0
        self.captions = {}
        self.buttons = {}
        self.status = ui.ByteImageProvider()
        self.win = ui.Window("Warehouse Lab | SIM", width=298, height=490,
                             flags=ui.WINDOW_FLAGS_NO_COLLAPSE | ui.WINDOW_FLAGS_NO_CLOSE)
        self.win.position_x = max(10, ui.Workspace.get_main_window_width() - 350)
        self.win.position_y = 68
        if ui.Workspace.get_window('Stage'):
            self.win.deferred_dock_in('Stage',ui.DockPolicy.CURRENT_WINDOW_IS_ACTIVE)
        with self.win.frame:
            with ui.HStack():
                ui.Spacer()
                with ui.VStack(spacing=4, height=0, width=278):
                    ui.ImageWithProvider(self.status,width=278,height=184)
                    for row in ROWS:
                        with ui.HStack(height=30,spacing=6):
                            for key in row:
                                provider = ui.ByteImageProvider()
                                with ui.ZStack(width=136,height=30):
                                    ui.ImageWithProvider(provider,width=136,height=30)
                                    ui.Button('',width=136,height=30,tooltip=key,clicked_fn=lambda k=key:self.press(k),
                                       style={'Button':{'background_color':0x00000000},
                                              'Button:hovered':{'background_color':0x32FFFFFF},
                                              'Button:pressed':{'background_color':0x5282CDFF}})
                                self.buttons[key] = provider
                    ui.Label('  Alt + LMB  Orbit    |    Wheel  Zoom',height=18,style={'font_size':13,'color':0xFFC3C5C7})
                ui.Spacer()
        self.refresh(force=True)

    def press(self,key):
        if key == 'Exit':
            self.done = True
            return
        self.viewport.camera_path = CAMERA
        self.op.action(key)
        self.refresh(force=True)

    def refresh(self,force=False):
        now = time.perf_counter()
        if now-self.last < .14 and not force:
            return
        self.last = now
        s,f = self.op.snap,self.op.flow
        state = '정체 발생' if f.jammed else ('운전 중' if f.running else '일시정지')
        accent = '#FF8A75' if f.jammed else '#61DFCA' if f.running else '#FFD484'
        image = Image.new('RGBA',(556,368),'#151E28')
        draw = ImageDraw.Draw(image)
        def line(x,y,text,size,color='#EAF1F6'):
            draw.text((x,y),text,fill=color,font=font(size),anchor='lt')
        line(24,20,'자동창고   /   모의 운전',26,'#BED1E2')
        line(392,20,state,26,accent)
        line(24,77,s['id'],39)
        line(278,81,STAGES[s['stage']],30,accent)
        line(24,143,f"크레인 {s['lane']:02d}   →   도크 {s['dock']:02d}       출하 {f.shipped}건",25)
        draw.rounded_rectangle((26,196,530,205),radius=4,fill='#374350')
        fill = int(s['progress']*504)
        if fill:
            draw.rectangle((26,196,26+fill,205),fill=accent)
        x,y,z = s['pos']
        line(24,231,f'X {x:.1f}    Y {y:.1f}    Z {z:.1f} m',23,'#BBCBDC')
        line(24,287,VIEWS[self.op.mode],24)
        line(316,287,f'{f.elapsed:.1f} s  /  {f.speed}x',23,'#BED1E2')
        if f.jammed:
            line(24,331,'정체 해제를 누르면 이송이 재개됩니다.' if f.running else '정체 해제 후 운전을 재개하세요.',20,accent)
        else:
            line(24,331,'청록색 테두리로 현재 화물을 표시합니다.',20,'#95ACBE')
        send(self.status,image)
        labels = dict(VIEWS, Pause='일시정지' if f.running else '운전 재개', Jam='정체 해제' if f.jammed else '정체 발생',
                      Reset='초기화',Speed=f'속도  {f.speed}x', Exit='실습 종료')
        if self.op.mode == 'Tour':
            labels['Tour'] = '순회 중지'
        for key, provider in self.buttons.items():
            bg = '#185E5D' if key==self.op.mode else '#303F50'
            if key == 'Jam':
                bg = '#903F34' if f.jammed else '#654037'
            if self.captions.get(key) != (labels[key],bg):
                face = Image.new('RGBA',(272,60),bg)
                ImageDraw.Draw(face).text((136,28),labels[key],font=font(26),fill='#F0F6FF',anchor='mm')
                send(provider,face)
                self.captions[key] = labels[key],bg

    def smoke(self, frame):
        import omni.kit.renderer_capture
        if frame in (55,115):
            suffix = 'start' if frame==55 else 'jam'
            capture = omni.kit.renderer_capture.acquire_renderer_capture_interface()
            print('CAPTURE',capture.capture_next_frame_swapchain((HERE/'evidence'/f'ui-{suffix}.png').as_posix()),flush=True)
        actions = {60:'Infeed',68:'Follow',82:'Jam',122:'Jam',130:'Speed',140:'Pause',150:'Reset',
                   160:'Racks',170:'Docks',180:'Top',190:'Tour',205:'Tour',210:'Overview',225:'Exit'}
        if frame in actions:
            self.press(actions[frame])
        if frame == 115:
            assert self.op.flow.jammed and self.op.mode == 'Follow'
        if frame == 225:
            print('UI_CHECK_OK',flush=True)

    def close(self):
        self.win.destroy()
