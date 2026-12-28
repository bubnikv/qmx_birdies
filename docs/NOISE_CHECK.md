# Noise check for your QMX: step by step

**What is it for?** The QMX is a little noisier at a few places on the bands, for example near 28.103 MHz. We think that this noise comes from a clock inside the radio ([explanation](AUDIO_CLOCK_NOISE.md)). So far only one radio was measured in detail. Your radio can show whether the explanation is right.

**What do you have to do?** Start one program, wait about 20 minutes, and send us one file. You need no knowledge of programming.

**Is it safe?** The program only listens. It never switches the radio to transmit. It changes the frequency and one setting (IQ mode), and puts both back at the end.

## What you need
- A QMX or QMX+ and its USB cable
- A 50 ohm dummy load that can take the full power of the radio, just in case
- A computer with Windows 10 or 11 and internet

## Step 1: install Python (only once)
Python is a free program that ours needs.

1. Click the Windows **Start** button, type **Microsoft Store** and open it.
2. In the search field at the top type **Python 3.13**.
3. Choose **Python 3.13** from the **Python Software Foundation**. It is free.
4. Click **Get** or **Install**, and wait until it has finished. Close the Store.

## Step 2: get our program (only once)
1. Click this link: [qmx_noise_check.zip](https://github.com/bubnikv/qmx_birdies/raw/main/download/qmx_noise_check.zip). The file goes to your **Downloads** folder.
2. Open the **Downloads** folder. Click **qmx_noise_check** with the *right* mouse button and choose **Extract All...**, then **Extract**.
3. A new window with a folder opens. Open this folder. You see a file called **START_NOISE_CHECK**.

## Step 3: prepare the radio
1. Take the **antenna off** and put the **dummy load** on the antenna socket. This is important: with an antenna we would measure the band and not the radio.
2. Connect the power supply and the USB cable. Switch the radio on.
3. Wait **15 minutes**, so that the radio is warm.
4. Close WSJT-X and every other program that uses the radio.

## Step 4: measure
1. Double-click **START_NOISE_CHECK**. A black window opens.
   - If Windows shows a blue box "Windows protected your PC": click **More info**, then **Run anyway**. Windows shows this for every program that it does not know. Do this only if you got the file from the link above.
   - If Windows asks "Do you want to run this file?": click **Run**.
2. The first time, the program gets three helper packages from the internet. This takes a minute or two.
3. The program asks whether everything is ready. Type **y** and press **Enter**.
4. Wait about 20 minutes. The window shows how much is done. The frequency on the radio keeps changing; this is normal. Please do not touch the radio or the USB cable.
5. At the end the window says **FINISHED**, and a page with pictures of your radio's noise opens.

This is the end of the window from our radio, which has no 10 m band. The numbers of yours will differ:

```
  10 m: This radio does not tune there, skipped
  100 % done
Last part, about 2 minutes ...

RESULT
  15 m: noise hill calculated at 21314.5 kHz, found at 21314.8 kHz, 8 dB high
  15 m: noise hill calculated at 21080.4 kHz, found at 21080.4 kHz, 6 dB high
  20 m: noise hill calculated at 14242.4 kHz, found at 14242.2 kHz, 6 dB high
  20 m: noise hill calculated at 14057.6 kHz, found at 14057.8 kHz, 5 dB high
  recordings 486, discarded 3, sound dropouts 0

FINISHED. The radio has its old settings again.
```

And this is a part of the page with pictures. Each dot is one recording. The dashed line is the place that we calculated before measuring:

![Part of the result page of our radio](fig/noise_check_result.png)

## Step 5: send us the result
In the folder with START_NOISE_CHECK there is now a file called **SEND_THIS_FILE**. Attach it to an e-mail or to your message in the forum. Please also write:

- QMX or QMX+, and the board revision if you know it
- the supply voltage
- that the dummy load was connected

The file holds only the measurement and the firmware version. It holds no call sign, no serial number and nothing about your computer.

Please keep the file **KEEP_THIS_FILE** for a while. It is larger, and we may ask for it later. Now you can put the antenna back.

## If something goes wrong
Nothing can break. Take a photo of the black window and send it to us.

| What you see | What to do |
|---|---|
| "Python is missing or too old" | Do step 1 again, then start again |
| "The files are still inside the ZIP file" | Do point 2 of step 2: Extract All |
| "The radio was not found, or it did not answer" | Is the radio on? Is the USB cable in? Is WSJT-X closed? Then switch the radio off and on, and start again |
| "This radio does not tune there, skipped" | Normal if your radio does not have this band |
| The window closed or stopped before FINISHED | Switch the radio off and on, and start again |
| You want to stop | Press the keys Ctrl and C together. The radio gets its old settings back |

If the radio sounds strange afterwards, switch it off and on, and check in its menu that *IQ mode* is off.

*For Linux and Mac, not tested:* `pip install numpy pyserial sounddevice`, then `python qmx_noise_check.py`.
