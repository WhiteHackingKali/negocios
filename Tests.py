import time
import logging

import pygame
import vgamepad as vg

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)


class RobloxController:
    def __init__(self):
        self.running = False
        self.joy = None
        self.gamepad = None

        self.config = {
            "steering_sens": 1.5,
            "steering_curve": 0.5,
            "deadzone": 0.02,
            "throttle_curve": 2.2,
            "brake_curve": 2.2,

            "axis_steering": 0,
            "axis_throttle": 1,
            "axis_brake": 2,

            "btn_b": 1,
            "btn_x": 4,
            "btn_RB": 3,
            "btn_LB": 2,
        }

    def process_steering(self, val: float) -> int:
        if abs(val) < self.config["deadzone"]:
            return 0

        val *= self.config["steering_sens"]
        val = max(-1.0, min(1.0, val))

        if val != 0:
            val = (abs(val) ** self.config["steering_curve"]) * (1 if val > 0 else -1)

        return int(val * 32767)

    def process_trigger(self, val: float, curve: float) -> int:
        # Alguns joysticks já retornam 0~1, outros podem variar.
        if val < 0:
            val = 0.0

        if val < 0.05:
            return 0

        val = min(1.0, val)
        val = val ** curve
        return int(val * 255)

    def setup(self):
        pygame.init()
        pygame.joystick.init()

        joystick_count = pygame.joystick.get_count()
        if joystick_count == 0:
            raise RuntimeError("Nenhum joystick detectado pelo pygame.")

        self.joy = pygame.joystick.Joystick(0)
        self.joy.init()

        self.gamepad = vg.VX360Gamepad()

        logging.info(f"Joystick detectado: {self.joy.get_name()}")
        logging.info("Controle virtual Xbox inicializado com sucesso.")

    def update_buttons(self):
        if self.joy.get_button(self.config["btn_b"]):
            self.gamepad.press_button(button=vg.XUSB_BUTTON.XUSB_GAMEPAD_B)
        else:
            self.gamepad.release_button(button=vg.XUSB_BUTTON.XUSB_GAMEPAD_B)

        if self.joy.get_button(self.config["btn_x"]):
            self.gamepad.press_button(button=vg.XUSB_BUTTON.XUSB_GAMEPAD_X)
        else:
            self.gamepad.release_button(button=vg.XUSB_BUTTON.XUSB_GAMEPAD_X)

        if self.joy.get_button(self.config["btn_RB"]):
            self.gamepad.press_button(button=vg.XUSB_BUTTON.XUSB_GAMEPAD_RIGHT_SHOULDER)
        else:
            self.gamepad.release_button(button=vg.XUSB_BUTTON.XUSB_GAMEPAD_RIGHT_SHOULDER)

        if self.joy.get_button(self.config["btn_LB"]):
            self.gamepad.press_button(button=vg.XUSB_BUTTON.XUSB_GAMEPAD_LEFT_SHOULDER)
        else:
            self.gamepad.release_button(button=vg.XUSB_BUTTON.XUSB_GAMEPAD_LEFT_SHOULDER)

    def loop(self):
        self.running = True
        logging.info("Roblox controller iniciado.")

        try:
            while self.running:
                # Melhor que só pump() para manter leitura mais consistente
                pygame.event.get()

                steer_raw = self.joy.get_axis(self.config["axis_steering"])
                throttle_raw = self.joy.get_axis(self.config["axis_throttle"])
                brake_raw = self.joy.get_axis(self.config["axis_brake"])

                lx = self.process_steering(steer_raw)
                rt = self.process_trigger(throttle_raw, self.config["throttle_curve"])
                lt = self.process_trigger(brake_raw, self.config["brake_curve"])

                self.gamepad.left_joystick(x_value=lx, y_value=0)
                self.gamepad.right_trigger(value=rt)
                self.gamepad.left_trigger(value=lt)

                self.update_buttons()
                self.gamepad.update()

                time.sleep(0.01)

        finally:
            self.shutdown()

    def shutdown(self):
        logging.info("Encerrando Roblox controller...")

        self.running = False

        try:
            if self.gamepad:
                self.gamepad.reset()
                self.gamepad.update()
        except Exception as e:
            logging.warning(f"Falha ao resetar gamepad virtual: {e}")

        try:
            pygame.joystick.quit()
            pygame.quit()
        except Exception as e:
            logging.warning(f"Falha ao encerrar pygame: {e}")

        logging.info("Roblox controller finalizado.")


if __name__ == "__main__":
    controller = RobloxController()

    try:
        controller.setup()
        controller.loop()
    except KeyboardInterrupt:
        logging.info("Interrompido pelo usuário.")
        controller.shutdown()
    except Exception as e:
        logging.error(f"Erro: {e}")
        controller.shutdown()