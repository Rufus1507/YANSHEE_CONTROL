"""
tts_engine.py — TTS tiếng Việt qua Google TTS + SSH tới Yanshee.

Chuyển text → MP3 → SFTP lên robot → phát qua loa Yanshee.
Tích hợp sẵn vào kiến trúc EventBus, chạy trên thread riêng
để KHÔNG block luồng Camera/Recognition chính.

GIẢI QUYẾT THÁCH THỨC #1 (Blocking):
- Tất cả thao tác I/O (gTTS, SSH, SFTP) đều chạy trên background thread.
- Chỉ giao tiếp với hệ thống chính qua EventBus.

GIẢI QUYẾT THÁCH THỨC #3 (Tài nguyên):
- SSH connection được tạo/đóng cho mỗi lần phát, tránh giữ kết nối zombie.
- File MP3 tạm được dọn dẹp sau khi phát xong.
"""
import os
import threading
import tempfile
from logs.logger import get_logger
from config import YANSHEE_IP

logger = get_logger(__name__)

_tts_lock = threading.Lock()

# SSH credentials cho Yanshee (Raspberry Pi bên trong)
_ROBOT_SSH_USER = "pi"
_ROBOT_SSH_PASS = "raspberry"
_ROBOT_SSH_PORT = 22


class VietnameseTTS:
    """Chuyển text tiếng Việt → MP3 → phát trên loa Yanshee qua SSH."""

    def __init__(self, robot_ip: str | None = None):
        self._robot_ip = robot_ip or YANSHEE_IP
        self._ssh_user = _ROBOT_SSH_USER
        self._ssh_pass = _ROBOT_SSH_PASS

    def speak(self, text: str) -> bool:
        """
        Phát âm thanh text tiếng Việt theo cấu hình AUDIO_OUTPUT_MODE:
        - "PC": Chỉ phát qua loa máy tính (speak_local).
        - "ROBOT": Chỉ phát qua loa Yanshee robot (SSH + mpg123).
        - "BOTH": Phát đồng thời cả loa máy tính và loa robot.
        """
        if not text or not text.strip():
            return False

        from config import AUDIO_OUTPUT_MODE
        mode = AUDIO_OUTPUT_MODE.upper()
        play_robot = mode in ("ROBOT", "BOTH")
        play_pc = mode in ("PC", "BOTH")

        if play_pc and not play_robot:
            return self.speak_local(text)

        # Nếu phát cả hai (BOTH), phát loa PC song song trên background thread
        if play_robot and play_pc:
            pc_thread = threading.Thread(
                target=self.speak_local,
                args=(text,),
                name="TTS_PC_Parallel",
                daemon=True,
            )
            pc_thread.start()

        # Phát trên loa robot
        robot_ok = self._speak_robot_ssh(text)

        if not robot_ok and not play_pc:
            # Fallback sang PC nếu robot lỗi mà chưa phát PC
            logger.warning("[TTS-VN] Loa robot lỗi -> Tự động fallback phát qua loa PC")
            return self.speak_local(text)

        return robot_ok or play_pc

    def _speak_robot_ssh(self, text: str) -> bool:
        """Phát file MP3 trên robot qua SSH + mpg123."""
        tmp_path = None
        try:
            # 1. Tạo MP3 bằng gTTS
            from gtts import gTTS
            tts = gTTS(text=text, lang='vi', slow=False)

            # Lưu vào file tạm
            fd, tmp_path = tempfile.mkstemp(suffix=".mp3", prefix="yanshee_tts_")
            os.close(fd)
            tts.save(tmp_path)
            logger.info(f"[TTS-VN] Đã tạo MP3: {os.path.basename(tmp_path)}")

            # 2. Gửi qua SSH + SFTP
            import paramiko
            ssh = paramiko.SSHClient()
            ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
            ssh.connect(
                self._robot_ip,
                port=_ROBOT_SSH_PORT,
                username=self._ssh_user,
                password=self._ssh_pass,
                timeout=5,
            )

            remote_path = f"/home/{self._ssh_user}/tts_output.mp3"
            sftp = ssh.open_sftp()
            sftp.put(tmp_path, remote_path)
            sftp.close()
            logger.info(f"[TTS-VN] Đã upload MP3 lên robot ({self._robot_ip})")

            # 3. Phát bằng mpg123
            _, stdout, stderr = ssh.exec_command(f"mpg123 {remote_path}")
            exit_code = stdout.channel.recv_exit_status()
            ssh.close()

            if exit_code == 0:
                logger.info(f"[TTS-VN] Robot đã phát xong: '{text[:50]}...'")
                return True
            else:
                err = stderr.read().decode("utf-8", errors="replace")
                logger.warning(f"[TTS-VN] mpg123 exit code {exit_code}: {err}")
                return False

        except ImportError as e:
            logger.error(f"[TTS-VN] Thiếu thư viện: {e}. "
                         f"Chạy: pip install gTTS paramiko")
            return False
        except Exception as e:
            logger.warning(f"[TTS-VN] Không thể kết nối SSH phát qua loa Robot: {e}")
            return False
        finally:
            if tmp_path and os.path.exists(tmp_path):
                try:
                    os.unlink(tmp_path)
                except OSError:
                    pass

    def speak_local(self, text: str) -> bool:
        """
        Fallback: Phát TTS trên máy tính local (qua pygame mixer hoặc local SpeechEngine).
        Dùng khi robot offline. Đảm bảo gọi được liên tục nhiều lần không kẹt luồng.
        """
        if not text or not text.strip():
            return False

        with _tts_lock:
            tmp_path = None
            try:
                from gtts import gTTS
                import time

                fd, tmp_path = tempfile.mkstemp(suffix=".mp3", prefix="local_tts_")
                os.close(fd)
                tts = gTTS(text=text, lang='vi', slow=False)
                tts.save(tmp_path)

                # Ưu tiên pygame mixer
                try:
                    import pygame
                    if not pygame.mixer.get_init():
                        pygame.mixer.init()
                    pygame.mixer.music.load(tmp_path)
                    pygame.mixer.music.play()
                    while pygame.mixer.music.get_busy():
                        time.sleep(0.05)
                    try:
                        pygame.mixer.music.stop()
                        pygame.mixer.music.unload()
                    except Exception:
                        pass
                    logger.info(f"[TTS-VN] Loa PC đã phát: '{text[:50]}...'")
                    return True
                except Exception as pg_err:
                    logger.debug(f"[TTS-VN] pygame playback error: {pg_err}")

                # Fallback playsound
                try:
                    import playsound
                    playsound.playsound(tmp_path)
                    return True
                except Exception:
                    pass

            except Exception as e:
                logger.warning(f"[TTS-VN] Lỗi gTTS/loa ({e}), chuyển sang local SpeechEngine...")
                try:
                    from robot.speech_engine import SpeechEngine
                    return SpeechEngine().say(text)
                except Exception as se_err:
                    logger.error(f"[TTS-VN] Local speech engine failed: {se_err}")
                    return False
            finally:
                if tmp_path and os.path.exists(tmp_path):
                    try:
                        os.unlink(tmp_path)
                    except OSError:
                        pass
            return False
