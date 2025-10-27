import pygame, time, sys, os
print("pygame", pygame.version.ver)
try:
    pygame.mixer.pre_init(44100, -16, 2, 512)  # giảm lag
except Exception as e:
    print("pre_init err:", e)

pygame.init()
try:
    pygame.mixer.init()
except Exception as e:
    print("mixer init err:", e)

print("mixer.get_init():", pygame.mixer.get_init())
print("cwd:", os.getcwd())

# CHỈNH tên file cho đúng đường dẫn của bạn
SND_PATH = r"sfx\win_1.wav"  # hoặc "click.wav" nếu cùng thư mục
print("exists:", os.path.exists(SND_PATH))

try:
    snd = pygame.mixer.Sound(SND_PATH)
    snd.set_volume(0.8)  # 0..1
    print("Playing...")
    snd.play()
    time.sleep(1.5)      # đợi cho nó kịp phát
except Exception as e:
    print("load/play error:", e)
finally:
    pygame.mixer.quit()
    pygame.quit()
