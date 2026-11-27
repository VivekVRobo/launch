# Copyright 2026 Open Source Robotics Foundation, Inc.
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

"""Regression test for SIGINT handling during LaunchService startup."""

import os
import signal
import threading
import time

from launch import LaunchDescription
from launch import LaunchService
from launch.actions import OpaqueFunction


def test_launch_service_does_not_raise_default_sigint_from_callback():
    """A SIGINT during a launch callback should be handled by LaunchService."""
    service = LaunchService()

    def send_sigint():
        time.sleep(0.05)
        os.kill(os.getpid(), signal.SIGINT)

    def trigger_sigint(context):
        thread = threading.Thread(target=send_sigint)
        thread.start()
        time.sleep(0.1)
        thread.join(timeout=1.0)
        assert not thread.is_alive()

    service.include_launch_description(LaunchDescription([
        OpaqueFunction(function=trigger_sigint),
    ]))

    assert service.run() == 0
    assert signal.getsignal(signal.SIGINT) is signal.default_int_handler
