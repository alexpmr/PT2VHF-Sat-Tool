# Graph Report - PT2VHF-Sat-Tool  (2026-12-02)

## Corpus Check
- 173 files · ~237,196 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 6 file(s) not represented in the graph (top: (none) 3, .cmd 2, .rules 1)

## Summary
- 2845 nodes · 6464 edges · 147 communities (113 shown, 34 thin omitted)
- Extraction: 93% EXTRACTED · 7% INFERRED · 0% AMBIGUOUS · INFERRED: 426 edges (avg confidence: 0.87)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `b04eb6c0`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- MainWindow
- PT2VHF Sat Tool
- math
- subprocess
- RotorUiMixin
- .track_cat_frequencies
- Auditoria do backlog ativo — 05/11/2026 (revisado para v1.3.18)
- .log
- .init_ui
- .background
- i18n_runtime.py
- test_updater.py
- operations.py
- lcd_radios.py
- rig_with_sim
- .background_result
- PT2VHF Sat Tool — backlog
- SdrPanel
- SstvPanel
- core.py
- FT817
- test_geolocation.py
- GS232Rotor
- json
- updater.py
- web_ui.py
- rtl_driver.py
- pathlib
- DisplayWindow
- lcd.py
- sstv.py
- TS2000
- dsp.py
- _Matrix
- Rigctld
- rotor_ui.py
- Decoder
- threading
- sdr_panel.py
- _Style
- rigs.py
- crash_diagnostics.py
- _Seven
- lcd_bezel.py
- Icom
- RxAudioDebug
- test_v113_batch_doppler.py
- appearance.py
- test_v110_features.py
- AudioRing
- ax25.py
- test_v190_radios_dde_forecast.py
- test_v170_display_rotor_ota.py
- YaesuText
- _Gauge
- re
- os
- FT847
- RotctldRotor
- form_sizing.py
- datetime
- LcdDisplay
- KenwoodText
- LocalStatusServer
- cat.py
- Config
- test_v1313_update_prompt.py
- requests
- app.py
- forecast.py
- test_v190_sstv.py
- make_satellite
- test_v138_so50_catalog.py
- _Digital
- sdr.py
- SdrReceiver
- test_v198_reversa_fixes.py
- .start_sdr
- telemetry.py
- pytest
- test_v130_catalog_aos.py
- RadioState
- test_kiss_client_receives_soundmodem_frames
- quality.py
- ResourceMeter
- WaterfallWidget
- download_update
- test_v171_web_lan.py
- .drain
- TelemetryDecoder
- .start
- test_v191_rx_audio_debug.py
- test_v197_satnogs_bulk.py
- test_v150_rtl_driver.py
- steps
- test_web_ui.py
- aprs_info.py
- media.py
- .build_rotor_settings
- test_v180_callsign_users.py
- Pendentes
- include
- diagnostics.py
- __init__.py
- RotorCompass
- test_v172_versioned_binaries.py
- Identidade visual — PT2VHF Sat Tool (proposta inicial)
- Homologação em campo — PT2VHF Sat Tool (a partir da v1.9.3)
- jobs
- env
- numpy
- .try_auto_update
- .rotor_profile
- SimulatedSource
- SstvWorker
- build
- RtlSource
- test_v150_quality.py
- test_v171_radio_displays.py
- on
- with
- DopplerDispatcher
- update_failure_message
- test_cat_writes_only_safe_commands_in_simulation
- test_v172_top_buttons.py
- test_win10_installer.py
- Sprint ativa — prioridades e aceite
- Reversa
- publish_site
- PassRecorder
- FakeSocket
- test_v181_ota_relaunch.py
- prepare_release
- release
- test_v192_bezel.py
- Interface operacional renovada — v1.0.2
- Response
- BACKLOG.md
- Informações → Sobre (interpretação provisória da solicitação)
- v1.3.12 — distribuição Windows 10/11 x64 e diagnóstico contínuo Auto CAT (16/10/2026)
- P0/P1 — Auto CAT contínuo, padrão de 2 h, layout e categorias da aba Satélites (16/10/2026)

## God Nodes (most connected - your core abstractions)
1. `MainWindow` - 231 edges
2. `SdrPanel` - 60 edges
3. `PT2VHF Sat Tool` - 60 edges
4. `Auditoria do backlog ativo — 05/11/2026 (revisado para v1.3.18)` - 56 edges
5. `RotorUiMixin` - 55 edges
6. `PT2VHF Sat Tool — backlog` - 37 edges
7. `LocalStatusServer` - 36 edges
8. `Config` - 34 edges
9. `SstvPanel` - 33 edges
10. `_Matrix` - 30 edges

## Surprising Connections (you probably didn't know these)
- `Detalhamento dos itens resolvidos na v1.7.0` --references--> `LcdState`  [INFERRED]
  BACKLOG.md → sat_tool/lcd.py
- `Pendentes` --references--> `top_button_style()`  [INFERRED]
  BACKLOG.md → sat_tool/app.py
- `BUG crítico — Win7 não responde / Win10 encerra inesperadamente (v1.1.1)` --references--> `TS2000`  [INFERRED]
  BACKLOG.md → sat_tool/cat.py
- `Pendentes` --references--> `refresh_all_transmitters()`  [INFERRED]
  BACKLOG.md → sat_tool/catalog.py
- `Detalhamento dos itens resolvidos na v1.6.0 (e anteriores)` --references--> `footprint()`  [INFERRED]
  BACKLOG.md → sat_tool/core.py

## Import Cycles
- None detected.

## Communities (147 total, 34 thin omitted)

### Community 1 - "PT2VHF Sat Tool"
Cohesion: 0.03
Nodes (59): Abrir no navegador (local ou rede LAN), Ajustes adicionais v1.3.8 — CAT online e agenda automática, Atualização automática dentro do aplicativo, Correção de controle CAT v1.3.3 — **sub-receptor FC em vez de VFO B FB**, Correção de estabilidade v1.1.2 — fechamento inesperado / travamento, Correção v1.3.1 — sintonia automática CAT ao conectar (15/10/2026), Descrição do aplicativo, Diagnóstico CAT v1.3.2 — leitura TS-2000 e SAT/MAIN/SUB (+51 more)

### Community 2 - "math"
Cohesion: 0.05
Nodes (20): parse_coordinate_fields(), sanitize_map_pick(), valid_coordinates(), maidenhead_to_latlon(), apply_before_qt(), choose_scale(), clamp(), current_scale() (+12 more)

### Community 3 - "subprocess"
Cohesion: 0.07
Nodes (20): fit_aspect(), next_in(), test_operator_window_constructs_with_new_layout(), test_theme_applies_live_and_restores(), test_all_models_render_all_keys_at_any_width(), test_next_in_and_aspect_helpers(), test_window_cycles_keys_and_detaches_display(), test_rotor_settings_and_bar_in_window() (+12 more)

### Community 5 - ".track_cat_frequencies"
Cohesion: 0.08
Nodes (21): test_below_horizon_keeps_tuning_even_with_legacy_false(), test_crosses_aos_los_without_interrupting_auto_cat(), test_disabled_and_sat_off_do_not_write_outside_horizon(), test_horizon_independent_prediction_and_readback_scheduler(), StyledIndicator, test_cat_sync_uses_current_predicted_vs_readback_not_old_requested(), test_catsync_never_claims_success_with_stale_radio_reads(), test_fast_cat_scheduler_polls_actual_radio_frequencies_independently() (+13 more)

### Community 6 - "Auditoria do backlog ativo — 05/11/2026 (revisado para v1.3.18)"
Cohesion: 0.04
Nodes (49): Auditoria do backlog ativo — 05/11/2026 (revisado para v1.3.18), Detalhamento dos itens resolvidos na v1.7.0, [P0] Auto CAT contínuo — sincronização em tempo real sem botão manual (16/10/2026), [P0] Sintonia CAT falhou não significa rádio desconectado (16/10/2026), [P1] Alarme de aproximação AOS — popup sonoro 30 s antes do horizonte (15/10/2026), [P1] Auto CAT habilitado por padrão em novas instalações (16/10/2026), [P1] CAT TS-2000 — modos SAT, MAIN TX/SUB RX e perfis de bandas (16/10/2026), [P1] Catálogo orbital incompleto — SO-50, múltiplas fontes e categorias (15/10/2026) (+41 more)

### Community 7 - ".log"
Cohesion: 0.06
Nodes (4): BUG v1.0.2 — ao selecionar satélite/transponder, RX/TX não seguem Doppler, blocked(), task(), frequency_prediction()

### Community 8 - ".init_ui"
Cohesion: 0.05
Nodes (5): branding_asset(), close_welcome(), tick(), flag_icon(), set_locale()

### Community 9 - ".background"
Cohesion: 0.07
Nodes (5): run(), work(), progress(), top_button_style(), report_exception()

### Community 10 - "i18n_runtime.py"
Cohesion: 0.08
Nodes (31): combo_items(), _fill(), install(), _keep_space(), _load_dynamic(), locale(), _original(), PolishTranslator (+23 more)

### Community 11 - "test_updater.py"
Cohesion: 0.09
Nodes (22): characteristics_text(), operational_characteristics(), orbital_characteristics(), asset_name(), install_flavor(), parse_checksum_manifest(), safe_extract_portable(), select_release() (+14 more)

### Community 12 - "operations.py"
Cohesion: 0.11
Nodes (22): paired_linear_uplink(), clock_text(), orbital_age_days(), select_channel(), select_next_pass(), status_at(), capability(), choose_satellites() (+14 more)

### Community 13 - "lcd_radios.py"
Cohesion: 0.21
Nodes (25): freq_parts(), LcdState, _count(), _keys(), _meter(), paint_ft817(), paint_ft847(), paint_ft897() (+17 more)

### Community 14 - "rig_with_sim"
Cohesion: 0.08
Nodes (19): select_selected_satellite_pass(), rig_with_sim(), SerialCAT, test_cat_main_control_guard_does_not_send_any_frequency_or_mode_writes(), test_doppler_updates_sat_uplink_fb_not_independent_fc(), test_radio_poll_tracks_sat_uplink_from_fb_not_independent_fc(), test_read_only_diagnostic_reports_actual_radio_frequency_and_mode(), test_rx_only_does_not_tune_tx_sub_frequency() (+11 more)

### Community 16 - "PT2VHF Sat Tool — backlog"
Cohesion: 0.06
Nodes (35): BUG crítico — Win7 não responde / Win10 encerra inesperadamente (v1.1.1), BUG — Obter coordenadas do computador: provedor de localização indisponível (13/10/2026), BUG v1.1.0 — Instalador x64 rejeita Windows 10 (correção v1.1.1), Configurações — conexão CAT e rádio, Configurações — marcar a localização da estação diretamente no mapa, Configurações — Satélites amadores e favoritos da página principal, Configurações — TLE e efemérides orbitais (OMM principal), Correção v0.1.3 — NumPy (+27 more)

### Community 18 - "SstvPanel"
Cohesion: 0.12
Nodes (4): qimage_from_rgb(), rgb_from_qimage(), SstvPanel, stamp()

### Community 19 - "core.py"
Cohesion: 0.12
Nodes (11): task(), work(), footprint(), ground_track(), ground_track_between(), now_utc(), position(), predict_passes() (+3 more)

### Community 20 - "FT817"
Cohesion: 0.11
Nodes (10): bcd_frequency(), FT817, normalize_mode(), parse_bcd_frequency(), FakeFT817, test_bcd_frequency_examples(), test_ft817_holds_frequency_while_transmitting(), test_ft817_rx_and_split_tx_toggles_vfo_and_never_ptt() (+2 more)

### Community 21 - "test_geolocation.py"
Cohesion: 0.10
Nodes (13): GeoFix, lookup_approximate_ip(), nmea_checksum_valid(), _nmea_degrees(), parse_nmea_position(), read_gps_serial(), _sentence(), test_geofix_checks_bounds_non_finite_and_optional_altitude() (+5 more)

### Community 22 - "GS232Rotor"
Cohesion: 0.10
Nodes (9): available_ports(), GS232Rotor, move_command(), parse_position(), probe_port(), task(), FakeRotorSerial, test_rotor_protocol_and_safety_commands() (+1 more)

### Community 23 - "json"
Cohesion: 0.18
Nodes (18): age_hours(), cache_path(), _fetch_transmitter_pages(), load_group_omm(), load_omm(), load_orbits(), load_tle(), refresh_all_transmitters() (+10 more)

### Community 24 - "updater.py"
Cohesion: 0.12
Nodes (11): check_pending_update(), helper_creation_flags(), launch_staged_update(), mark_update_pending(), read_update_result(), start_update_helper(), update_script_args(), test_update_args_and_result_roundtrip() (+3 more)

### Community 25 - "web_ui.py"
Cohesion: 0.10
Nodes (13): task(), client_allowed(), detect_lan_ipv4(), firewall_rule_args(), firewall_rule_name(), firewall_rule_present(), _hidden(), lan_ipv4_candidates() (+5 more)

### Community 26 - "rtl_driver.py"
Cohesion: 0.14
Nodes (18): _bundle_root(), diagnose(), install_winusb(), linux_needs_setup(), linux_setup(), linux_setup_script(), linux_usb_present(), needs_preparation() (+10 more)

### Community 27 - "pathlib"
Cohesion: 0.11
Nodes (5): EventJournal, test_log_journal_exports_beyond_visible_4000_lines_and_cat_raw(), test_log_rotation_keeps_previous_history(), test_new_cat_defaults_and_existing_user_override(), test_log_export_includes_rx_debug()

### Community 28 - "DisplayWindow"
Cohesion: 0.11
Nodes (6): DisplayWindow, screen_for(), test_saved_screen_falls_back_to_primary(), __init__(), x(), y()

### Community 29 - "lcd.py"
Cohesion: 0.11
Nodes (11): countdown_parts(), countdown_text(), format_radio_hz(), indicator_tags(), paint_classic(), paint_ts2000(), smeter_text(), text_width() (+3 more)

### Community 30 - "sstv.py"
Cohesion: 0.10
Nodes (11): fit_image(), _martin(), Mode, _pd(), read_wav(), rgb_to_ycc(), _scottie(), _Tone (+3 more)

### Community 31 - "TS2000"
Cohesion: 0.17
Nodes (6): [P0] TS-2000 SAT ON mas CAT não lê/sintoniza — diagnóstico SA e UI visível (15/10/2026), decode_satellite_status(), frequency_command(), parse_frequency(), TS2000, test_cat_frequency_encoding()

### Community 32 - "dsp.py"
Cohesion: 0.14
Nodes (7): Demodulator, FirDecimator, float_to_pcm16(), lowpass_taps(), Mixer, power_spectrum_db(), test_v160_custom_filter_width()

### Community 34 - "Rigctld"
Cohesion: 0.17
Nodes (6): Rigctld, test_rigctld_rx_and_split_tx(), ScriptedSocket, test_a3_rigctld_desconectar_nao_reabre(), test_a3_rigctld_sem_resposta_na_conexao_fecha_o_socket(), test_a3_rigctld_timeout_nao_desalinha_as_respostas()

### Community 35 - "rotor_ui.py"
Cohesion: 0.16
Nodes (12): antenna_line(), calibrated_north_offset(), jog_target(), needs_move(), plan_pass(), fits(), flip(), RotorProfile (+4 more)

### Community 36 - "Decoder"
Cohesion: 0.15
Nodes (5): Decoder, hz_to_value(), Image, _lowpass(), ycc_to_rgb()

### Community 37 - "threading"
Cohesion: 0.13
Nodes (12): _ft817_read(), _open(), probe_ft817(), probe_ts2000(), scan(), ScanResult, factory_for(), factory() (+4 more)

### Community 40 - "rigs.py"
Cohesion: 0.12
Nodes (9): civ_frame(), civ_frequency(), icom_model_for_address(), parse_civ_frequency(), FakeCiv, test_civ_frequency_matches_the_ic746_line_from_pu2mus(), DualCiv, _ptt_frames() (+1 more)

### Community 41 - "crash_diagnostics.py"
Cohesion: 0.18
Nodes (14): main(), main(), _append_event(), clean_shutdown(), diagnostic_dir(), heartbeat(), install_diagnostics(), global_exception() (+6 more)

### Community 42 - "_Seven"
Cohesion: 0.12
Nodes (6): make_radio_style(), _Seven847, theme_for(), _Vfd790, _seg_polys(), _Seven

### Community 43 - "lcd_bezel.py"
Cohesion: 0.13
Nodes (7): _font(), glass(), _knob(), layout(), paint_background(), paint_overlay(), _text()

### Community 44 - "Icom"
Cohesion: 0.24
Nodes (5): Icom, test_icom_driver_tunes_skips_echo_and_never_keys_ptt(), test_icom_wrong_address_times_out(), test_icom_9700_same_rig_uses_sub_for_rx_main_for_tx_and_sat_mode(), test_icom_single_band_rig_keeps_vfo_split()

### Community 45 - "RxAudioDebug"
Cohesion: 0.17
Nodes (4): RxAudioDebug, _stamp(), test_disabled_debug_writes_nothing(), test_log_records_summary_underrun_retune_and_gui_stall_with_stack()

### Community 46 - "test_v113_batch_doppler.py"
Cohesion: 0.12
Nodes (10): cat_doppler_allowed(), change_selection(), transmitter_batch_ids(), test_batch_default_habilitados_and_single_or_filtered(), test_bulk_selection_all_without_cached_transponders(), test_cat_out_of_view_setting_defaults_on_and_persists(), test_predicted_doppler_independent_of_visibility_and_cat_protected(), test_full_frequency_update_includes_unselected_and_unfiltered_satellites() (+2 more)

### Community 47 - "appearance.py"
Cohesion: 0.21
Nodes (11): contrast_ratio(), display_dim(), _hex(), is_alert(), luminance(), _rgb(), text_contrast(), transform() (+3 more)

### Community 48 - "test_v110_features.py"
Cohesion: 0.13
Nodes (8): format_frequency(), frequency_label(), parse_mhz_input(), test_display_entry_roundtrip(), test_radio10_requested_format_and_full_hz_display(), test_reject_ambiguous_frequency_inputs(), test_satnogs_failed_second_page_preserves_prior_cache(), test_transponder_frequency_cache_is_written_only_after_full_valid_response()

### Community 49 - "AudioRing"
Cohesion: 0.15
Nodes (5): AudioRing, RingDevice, test_ring_plays_continuously_with_clock_drift_and_bursty_producer(), test_ring_silence_before_prime_and_recovers(), test_ring_counts_drops()

### Community 50 - "ax25.py"
Cohesion: 0.15
Nodes (10): AfskDemodulator, build_ui_frame(), crc_x25(), decode_address(), encode_address(), fcs_ok(), frame_to_text(), HdlcDeframer (+2 more)

### Community 51 - "test_v190_radios_dde_forecast.py"
Cohesion: 0.14
Nodes (7): available(), dde_mode(), DdeServer, tracking_text(), test_dde_server_answers_a_real_dde_client(), test_forecast_window_opens_from_the_main_window(), test_orbitron_tracking_text_for_wispdde()

### Community 52 - "test_v170_display_rotor_ota.py"
Cohesion: 0.11
Nodes (8): radial_kmh_text(), make_radio(), SlowSA, test_ab_swap_refused_explains_panel_fallback(), test_ab_swap_waits_for_radio_readback(), test_every_model_renders_with_clickable_keys(), test_radial_velocity_in_kmh(), test_window_settings_tabs_cat_details_and_pass_table()

### Community 53 - "YaesuText"
Cohesion: 0.17
Nodes (4): YaesuText, FakeYaesuText, test_yaesu_text_ft991a_rx_vfo_a_tx_vfo_b_no_ptt(), test_yaesu_text_waits_while_transmitting()

### Community 54 - "_Gauge"
Cohesion: 0.15
Nodes (5): AzimuthGauge, ElevationGauge, _fmt(), _Gauge, _pen()

### Community 55 - "re"
Cohesion: 0.16
Nodes (7): build(), main(), main(), sha256(), vtuple(), write_parts(), test_helper_skips_itself_when_walking_the_app_process_tree()

### Community 56 - "os"
Cohesion: 0.13
Nodes (9): resolve_language(), translated(), test_six_languages_have_core_satellite_controls(), test_env_override_for_system_language(), test_language_resolution_from_system(), test_ten_languages_cover_every_catalogued_string(), test_top_menu_switches_language_live_and_every_visible_string_is_translated(), test_dynamic_catalog_is_aligned_in_every_language() (+1 more)

### Community 57 - "FT847"
Cohesion: 0.19
Nodes (4): FT847, FakeFT847, test_ft847_alone_uses_main_vfo(), test_ft847_sat_mode_full_duplex()

### Community 58 - "RotctldRotor"
Cohesion: 0.21
Nodes (6): make_rotor(), parse_address(), probe_rotctld(), RotctldRotor, test_parse_address(), test_rotctld_read_move_stop_and_errors()

### Community 59 - "form_sizing.py"
Cohesion: 0.17
Nodes (11): v1.7.1 — estilos de rádio, rotores, aparência, idiomas e acesso pela rede (11/11/2026), _add_trailing_space(), _advance(), combo_width(), fit_combo_to_current(), fit_settings(), fit_widget(), keep_combo_fitted() (+3 more)

### Community 60 - "datetime"
Cohesion: 0.18
Nodes (9): add_alert(), due_alerts(), find_alert(), _parse(), remove_alert(), sync_with_passes(), row(), test_add_remove_and_late_30s_not_fired() (+1 more)

### Community 62 - "KenwoodText"
Cohesion: 0.19
Nodes (3): KenwoodText, FakeKenwood, test_kenwood_text_driver_split_without_ptt()

### Community 64 - "cat.py"
Cohesion: 0.18
Nodes (9): classify_port_error(), parse_extra(), parse_meter(), parse_power_setting(), parse_smeter(), port_error_text(), test_cat_telemetry_strict_parsers(), test_busy_and_other() (+1 more)

### Community 65 - "Config"
Cohesion: 0.13
Nodes (12): application_dir(), Config, test_legacy_out_of_view_false_is_migrated_to_always_on(), test_v1316_auto_selection_is_preserved(), test_v1316_default_satellites(), test_v1316_existing_selection_gains_defaults_once(), test_old_defaults_migrate_to_one_second_one_hz_and_custom_values_survive(), test_new_sources_are_on_by_default_and_added_once_to_old_configs() (+4 more)

### Community 66 - "test_v1313_update_prompt.py"
Cohesion: 0.15
Nodes (7): fake_window(), FakeBox, FakeConfig, setup(), test_later_snoozes_same_version_for_24_hours(), test_no_prompt_during_download_or_over_another_dialog(), test_update_now_starts_the_version_button_flow()

### Community 67 - "requests"
Cohesion: 0.20
Nodes (8): cache_dir(), _date(), fetch_info(), image_data_uri(), info_html(), load_cached(), _wikipedia_summary(), test_info_html_complete_partial_and_offline()

### Community 68 - "app.py"
Cohesion: 0.16
Nodes (8): _single_instance_mutex(), aos_label(), full_tooltip(), time_label(), _words(), qt_exec(), check_for_update(), test_aos_labels_today_tomorrow_date_and_midnight_crossing()

### Community 69 - "forecast.py"
Cohesion: 0.17
Nodes (10): duration_text(), forecast_passes(), local(), open_forecast(), calculate(), work(), export(), fill() (+2 more)

### Community 70 - "test_v190_sstv.py"
Cohesion: 0.24
Nodes (11): decode_audio(), encode(), error(), impair(), picture(), shift_tone(), test_noisy_signal_still_decodes_recognisable_picture(), test_round_trip_with_vis_and_clock_error() (+3 more)

### Community 71 - "make_satellite"
Cohesion: 0.16
Nodes (9): parse_tle(), _satnogs_tle_omm(), tle_catalog_number(), _tle_float(), tle_to_omm(), make_satellite(), test_tle_fields_with_implicit_exponent(), test_alpha5_catalog_numbers() (+1 more)

### Community 72 - "test_v138_so50_catalog.py"
Cohesion: 0.21
Nodes (8): cat_band(), cat_pair_diagnostic(), prioritized_transponders(), test_duplicate_satnogs_145850_436795_is_not_double_listed(), test_other_satellites_prefer_crossband_not_telemetry(), test_satnogs_transmitter_rows_can_be_telemetry_first(), test_so50_145850_436795_is_crossband_not_same_band(), test_telemetry_or_same_band_entry_cannot_preempt_so50_voice()

### Community 73 - "_Digital"
Cohesion: 0.15
Nodes (3): _Digital, make_style(), _Tft705

### Community 74 - "sdr.py"
Cohesion: 0.18
Nodes (8): detect_devices(), _librtlsdr(), SdrDevice, SdrSettings, _usb_strings(), _run(), test_detect_devices_without_hardware_is_graceful(), test_receiver_tracks_doppler_and_decodes_afsk()

### Community 75 - "SdrReceiver"
Cohesion: 0.18
Nodes (4): SdrReceiver, test_small_doppler_steps_do_not_retune_center(), test_set_decoder_keeps_the_running_afsk_demodulator(), test_a1_parar_gravacao_durante_recepcao_nao_derruba_o_sdr()

### Community 76 - "test_v198_reversa_fixes.py"
Cohesion: 0.14
Nodes (9): local_host_header(), _free_port(), _get(), SilentSerial, test_a4_settings_corrompido_abre_com_padroes(), test_a4_settings_que_nao_e_objeto(), test_a4_settings_valido_nao_e_tocado(), test_a5_host_local_aceito_e_rebinding_recusado() (+1 more)

### Community 78 - "telemetry.py"
Cohesion: 0.21
Nodes (8): work(), _coord(), make_record(), pipeline_for(), sids_payload(), upload_to_satnogs(), test_log_csv_and_sids_payload(), test_pipeline_choice_from_satnogs_transmitters()

### Community 79 - "pytest"
Cohesion: 0.18
Nodes (11): satellite_mode_command(), doppler_frequencies(), transponder_options(), test_approaching_doppler_downlink_higher_uplink_lower(), test_cat_rejects_wrong_channel(), test_cat_sat_mode_keeps_memory_channel(), test_doppler_zero(), test_receding_doppler_downlink_lower_uplink_higher() (+3 more)

### Community 80 - "test_v130_catalog_aos.py"
Cohesion: 0.18
Nodes (10): eta_seconds(), format_duration(), selected_aos_alarm(), merge_orbits(), normalized_satellite_search(), satellite_search_text(), test_eta_requires_samples_and_never_goes_negative(), test_many_groups_deduplicate_by_norad_and_keep_categories() (+2 more)

### Community 81 - "RadioState"
Cohesion: 0.17
Nodes (7): RadioState, radio(), SplitCAT, test_fragmented_cat_readback_confirms_tune_without_write_replay(), test_incomplete_reply_never_claims_success(), test_split_frames_reassemble_to_complete_sa_fa_fb_fc_md(), test_unrelated_complete_reply_is_not_accepted_for_fa()

### Community 82 - "test_kiss_client_receives_soundmodem_frames"
Cohesion: 0.18
Nodes (7): kiss_escape(), kiss_unescape(), KissDecoder, KissTcpClient, test_kiss_decoder_splits_and_unescapes(), test_kiss_client_receives_soundmodem_frames(), serve()

### Community 83 - "quality.py"
Cohesion: 0.22
Nodes (7): in_shadow(), pass_quality(), PassQuality, sample_pass(), score_pass(), sun_unit_vector(), test_shadow_geometry()

### Community 84 - "ResourceMeter"
Cohesion: 0.22
Nodes (3): ProcessUsage, ResourceMeter, test_process_usage_reports_cpu_and_memory()

### Community 86 - "download_update"
Cohesion: 0.14
Nodes (4): AvailableUpdate, download_update(), is_official_asset(), test_ota_download_is_exactly_one_get_without_range()

### Community 87 - "test_v171_web_lan.py"
Cohesion: 0.30
Nodes (10): pin_hash(), valid_pin(), call(), control(), free_port(), login(), test_controls_blocked_when_disabled_and_need_pin_header_and_session(), test_display_png_route() (+2 more)

### Community 88 - ".drain"
Cohesion: 0.16
Nodes (3): work(), work(), work()

### Community 89 - "TelemetryDecoder"
Cohesion: 0.20
Nodes (4): TelemetryDecoder, TelemetryLog, test_satnogs_decoder_iss_frame_offline(), test_a7_sem_rede_nao_consulta_a_cada_quadro()

### Community 90 - ".start"
Cohesion: 0.23
Nodes (8): auth(), do_GET(), do_POST(), json(), respond(), _QuickHTTPServer, validate_control(), test_validate_control_never_accepts_ptt_or_raw_cat()

### Community 91 - "test_v191_rx_audio_debug.py"
Cohesion: 0.16
Nodes (4): busy_gui_routine(), FakeDongle, make_source(), test_streaming_source_keeps_reading_while_demodulation_takes_time()

### Community 92 - "test_v197_satnogs_bulk.py"
Cohesion: 0.15
Nodes (6): Response, test_bulk_transmitters_cancel_keeps_cache(), test_bulk_transmitters_one_request_grouped_locally(), get(), test_catnr_falls_back_to_satnogs_tle(), test_luca1_default_and_migration()

### Community 93 - "test_v150_rtl_driver.py"
Cohesion: 0.18
Nodes (3): FakeLib, test_detect_lists_connected_dongle_with_serial(), test_serial_failure_keeps_device()

### Community 94 - "steps"
Cohesion: 0.31
Nodes (13): steps, steps, steps, steps, steps, id, if, name (+5 more)

### Community 95 - "test_web_ui.py"
Cohesion: 0.22
Nodes (5): call(), free_port(), test_dashboard_http_is_read_only_and_no_cat_routes(), test_lan_requires_random_token_and_uses_http_only_cookie(), test_reject_privileged_or_invalid_port()

### Community 97 - "aprs_info.py"
Cohesion: 0.26
Nodes (7): describe(), distance_bearing(), latlon_to_maidenhead(), parse(), test_message_status_and_telemetry(), test_mic_e_and_non_aprs(), test_position_digipeater_distance_and_locator()

### Community 98 - "media.py"
Cohesion: 0.26
Nodes (5): find_photo(), photo_html(), _plain(), test_metadata_image_is_escaped(), test_no_imaginary_photo_for_short_name()

### Community 99 - ".build_rotor_settings"
Cohesion: 0.23
Nodes (3): group(), label(), form()

### Community 100 - "test_v180_callsign_users.py"
Cohesion: 0.18
Nodes (5): callsign_param(), update_url(), test_app_sends_callsign_only_when_enabled_and_station_set(), test_callsign_param_and_url(), test_check_for_update_sends_only_the_callsign()

### Community 101 - "Pendentes"
Cohesion: 0.18
Nodes (4): Pendentes, open_error_help(), test_open_error_help_mentions_zadig_on_windows(), test_a1_erro_de_disco_encerra_so_a_gravacao()

### Community 102 - "include"
Cohesion: 0.20
Nodes (10): architecture, dependencies, inno_arch, min_windows, os, pyinstaller, pytest, python (+2 more)

### Community 104 - "__init__.py"
Cohesion: 0.22
Nodes (3): Events, test_event_log_rotation_keeps_bounded_disk_usage(), test_worker_signal_executes_slot_in_gui_thread()

### Community 106 - "test_v172_versioned_binaries.py"
Cohesion: 0.27
Nodes (3): rename_portable_to_version(), versioned_portable_target(), test_portable_exe_renamed_after_ota()

### Community 107 - "Identidade visual — PT2VHF Sat Tool (proposta inicial)"
Cohesion: 0.22
Nodes (7): Aplicação planejada, Ativos vetoriais (fontes), Controle de mudança, Direção de marca, Identidade visual — PT2VHF Sat Tool (proposta inicial), Paleta, Tipografia

### Community 108 - "Homologação em campo — PT2VHF Sat Tool (a partir da v1.9.3)"
Cohesion: 0.22
Nodes (8): 1. Atualização automática (OTA), 2. Rotor G-5400B pelo ERC-M (GS-232) — depende do cabo, 3. Rádios por CAT, 4. RTL-SDR, 5. Tela e display, 6. Rede e idiomas, 7. Catálogo de satélites, Homologação em campo — PT2VHF Sat Tool (a partir da v1.9.3)

### Community 109 - "jobs"
Cohesion: 0.22
Nodes (8): name, needs, runs-on, jobs, build_unix, name, permissions, contents

### Community 110 - "env"
Cohesion: 0.25
Nodes (9): GH_TOKEN, QT_QPA_PLATFORM, QTWEBENGINE_CHROMIUM_FLAGS, RELEASE_TAG, SITE_DEPLOY_TOKEN, SITE_REPO, WDK_URL, env (+1 more)

### Community 111 - "numpy"
Cohesion: 0.53
Nodes (6): _peak(), test_fm_demod_recovers_tone_at_offset(), test_spectrum_peak_position(), test_usb_lsb_cw_produce_expected_pitch(), test_v160_fm_noise_squelch_opens_on_signal_and_closes_on_noise(), _tone_iq()

### Community 112 - ".try_auto_update"
Cohesion: 0.25
Nodes (3): _auto_self(), test_auto_update_defers_during_operation_and_respects_option_and_backoff(), test_auto_update_installs_without_prompt_when_free()

### Community 116 - "build"
Cohesion: 0.29
Nodes (8): name, needs, runs-on, strategy, strategy, build, fail-fast, matrix

### Community 117 - "RtlSource"
Cohesion: 0.32
Nodes (3): RtlSource, got(), run()

### Community 118 - "test_v150_quality.py"
Cohesion: 0.54
Nodes (6): q(), synthetic(), test_ao7_needs_sunlight_and_dead_satellite_is_penalized(), test_fast_doppler_penalizes_ssb_more_than_fm(), test_high_long_pass_beats_low_short_pass(), test_weekend_evening_fm_crowding_and_stars_range()

### Community 119 - "test_v171_radio_displays.py"
Cohesion: 0.39
Nodes (4): run(), test_light_key_cycles_only_allowed_colours_and_sdr_feeds_display_scope(), test_radio_models_render_keys_scope_and_restricted_backlights(), test_ft847_and_ft817_styles_render()

### Community 120 - "on"
Cohesion: 0.29
Nodes (7): on, pull_request, push, workflow_dispatch, branches, branches, tags

### Community 121 - "with"
Cohesion: 0.29
Nodes (7): with, architecture, path, python-version, ref, repository, token

### Community 126 - "test_v172_top_buttons.py"
Cohesion: 0.29
Nodes (3): test_connect_with_rotor_disabled_keeps_port_open_and_updates_bar(), test_rotor_icon_shows_and_hides_block_control_button_inside(), test_rotor_top_button_connects_and_disconnects()

### Community 128 - "Sprint ativa — prioridades e aceite"
Cohesion: 0.33
Nodes (6): Critério de liberação, P0 · Controle CAT contínuo — HOMOLOGADO em 06/11/2026 (v1.5.0), P1 · Aviso AOS 10 s — não entregue na v1.3.17, P1/P2 · Pendências anteriores mantidas, P1 · Responsividade da aba Operação — capturas de 05/11, Sprint ativa — prioridades e aceite

### Community 129 - "Reversa"
Cohesion: 0.33
Nodes (5): Como usar, Comportamento ao ativar, graphify, Regra não-negociável, Reversa

### Community 130 - "publish_site"
Cohesion: 0.33
Nodes (6): publish_site, concurrency, if, name, needs, runs-on

### Community 135 - "prepare_release"
Cohesion: 0.40
Nodes (5): prepare_release, release_tag, name, outputs, runs-on

### Community 136 - "release"
Cohesion: 0.40
Nodes (5): release, if, name, needs, runs-on

### Community 138 - "test_v192_bezel.py"
Cohesion: 0.60
Nodes (3): _run(), test_bezel_renders_every_model_and_keys_click(), test_bezel_settings_apply_live_and_persist()

### Community 139 - "Interface operacional renovada — v1.0.2"
Cohesion: 0.50
Nodes (4): Importante sobre validação, Interface operacional renovada — v1.0.2, Mapa corrigido (HTTP 418), Ícone oficial em todos os executáveis

## Knowledge Gaps
- **34 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `MainWindow` connect `MainWindow` to `math`, `RotorUiMixin`, `.track_cat_frequencies`, `.log`, `.init_ui`, `.background`, `.background_result`, `core.py`, `test_geolocation.py`, `pathlib`, `DisplayWindow`, `TS2000`, `crash_diagnostics.py`, `appearance.py`, `test_v170_display_rotor_ota.py`, `datetime`, `LcdDisplay`, `LocalStatusServer`, `Config`, `test_v1313_update_prompt.py`, `app.py`, `forecast.py`, `test_v138_so50_catalog.py`, `ResourceMeter`, `download_update`, `.check_pass_alerts`, `.build_rotor_settings`, `test_v180_callsign_users.py`, `.try_auto_update`?**
  _High betweenness centrality (0.172) - this node is a cross-community bridge._
- **Are the 30 inferred relationships involving `MainWindow` (e.g. with `TS2000` and `Config`) actually correct?**
  _`MainWindow` has 30 INFERRED edges - model-reasoned connections that need verification._
- **Should `MainWindow` be split into smaller, more focused modules?**
  _Cohesion score 0.04540540540540541 - nodes in this community are weakly interconnected._
- **Why does `Auditoria do backlog ativo — 05/11/2026 (revisado para v1.3.18)` connect `Auditoria do backlog ativo — 05/11/2026 (revisado para v1.3.18)` to `Sprint ativa — prioridades e aceite`, `Pendentes`, `.start_sdr`, `BACKLOG.md`, `v1.3.12 — distribuição Windows 10/11 x64 e diagnóstico contínuo Auto CAT (16/10/2026)`, `P0/P1 — Auto CAT contínuo, padrão de 2 h, layout e categorias da aba Satélites (16/10/2026)`, `form_sizing.py`, `TS2000`?**
  _High betweenness centrality (0.068) - this node is a cross-community bridge._
- **Are the 3 inferred relationships involving `SdrPanel` (e.g. with `AudioRing` and `RxAudioDebug`) actually correct?**
  _`SdrPanel` has 3 INFERRED edges - model-reasoned connections that need verification._
- **Should `PT2VHF Sat Tool` be split into smaller, more focused modules?**
  _Cohesion score 0.03389830508474576 - nodes in this community are weakly interconnected._
- **Why does `SdrPanel` connect `SdrPanel` to `sdr_panel.py`, `Icom`, `RxAudioDebug`, `.start_sdr`, `AudioRing`, `SstvPanel`, `test_v190_radios_dde_forecast.py`, `WaterfallWidget`, `.drain`?**
  _High betweenness centrality (0.050) - this node is a cross-community bridge._