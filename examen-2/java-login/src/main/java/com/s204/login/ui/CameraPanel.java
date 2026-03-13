package com.s204.login.ui;

import com.github.sarxos.webcam.Webcam;

import javax.imageio.ImageIO;
import javax.swing.ImageIcon;
import javax.swing.JLabel;
import javax.swing.JPanel;
import javax.swing.SwingUtilities;
import java.awt.BorderLayout;
import java.awt.Dimension;
import java.awt.Image;
import java.awt.image.BufferedImage;
import java.io.File;
import java.io.IOException;
import java.util.concurrent.Executors;
import java.util.concurrent.ScheduledExecutorService;
import java.util.concurrent.TimeUnit;

public class CameraPanel extends JPanel {

    private final JLabel imageLabel;
    private Webcam webcam;
    private ScheduledExecutorService executor;
    private volatile BufferedImage lastFrame;

    public CameraPanel() {
        setLayout(new BorderLayout());
        setBackground(Theme.BG_PANEL);
        setBorder(javax.swing.BorderFactory.createLineBorder(new java.awt.Color(60, 74, 102), 1));
        imageLabel = new JLabel("Camara no iniciada", JLabel.CENTER);
        imageLabel.setForeground(Theme.FG_SECONDARY);
        imageLabel.setBackground(Theme.BG_INPUT);
        imageLabel.setOpaque(true);
        imageLabel.setPreferredSize(new Dimension(480, 340));
        add(imageLabel, BorderLayout.CENTER);
    }

    public boolean iniciar() {
        try {
            webcam = Webcam.getDefault();
            if (webcam == null) {
                imageLabel.setText("No hay camara disponible");
                imageLabel.setForeground(Theme.ACCENT_RED);
                return false;
            }
            webcam.setViewSize(new Dimension(640, 480));
            webcam.open();

            executor = Executors.newSingleThreadScheduledExecutor();
            executor.scheduleAtFixedRate(() -> {
                if (webcam.isOpen()) {
                    BufferedImage frame = webcam.getImage();
                    if (frame != null) {
                        lastFrame = frame;
                        BufferedImage scaled = escalar(frame, 480, 340);
                        SwingUtilities.invokeLater(() -> {
                            imageLabel.setText("");
                            imageLabel.setIcon(new ImageIcon(scaled));
                            imageLabel.setOpaque(false);
                        });
                    }
                }
            }, 0, 80, TimeUnit.MILLISECONDS);
            return true;
        } catch (Exception ex) {
            imageLabel.setText("Error camara: " + ex.getMessage());
            imageLabel.setForeground(Theme.ACCENT_RED);
            return false;
        }
    }

    public File guardarSnapshotTemporal() throws IOException {
        if (lastFrame == null) {
            throw new IOException("No hay frame de camara disponible");
        }
        File tmp = File.createTempFile("face_snapshot_", ".jpg");
        ImageIO.write(lastFrame, "JPG", tmp);
        return tmp;
    }

    public void detener() {
        if (executor != null) {
            executor.shutdownNow();
        }
        if (webcam != null && webcam.isOpen()) {
            webcam.close();
        }
    }

    private BufferedImage escalar(BufferedImage src, int w, int h) {
        Image tmp = src.getScaledInstance(w, h, Image.SCALE_FAST);
        BufferedImage out = new BufferedImage(w, h, BufferedImage.TYPE_3BYTE_BGR);
        out.getGraphics().drawImage(tmp, 0, 0, null);
        return out;
    }
}
