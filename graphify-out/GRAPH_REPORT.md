# Graph Report - PT2VHF-Sat-Tool  (2026-12-12)

## Corpus Check
- 196 files · ~255,645 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 7 file(s) not represented in the graph (top: (none) 3, .cmd 2, .xml 1)

## Summary
- 3291 nodes · 7400 edges · 157 communities (125 shown, 32 thin omitted)
- Extraction: 93% EXTRACTED · 7% INFERRED · 0% AMBIGUOUS · INFERRED: 488 edges (avg confidence: 0.87)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `83f51c49`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- MainWindow
- PT2VHF Sat Tool
- pytest
- subprocess
- RotorUiMixin
- .track_cat_frequencies
- Auditoria do backlog ativo — 05/11/2026 (revisado para v1.3.18)
- .auto_tune_selected_satellite
- .init_ui
- .log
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
- test_v140_rigs.py
- test_geolocation.py
- GS232Rotor
- catalog.py
- updater.py
- web_ui.py
- rtl_driver.py
- pathlib
- DisplayWindow
- lcd.py
- sstv.py
- TS2000
- numpy
- _Matrix
- Rigctld
- rotor_ui.py
- Decoder
- threading
- qt_compat.py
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
- sdr_panel.py
- diagnostics.py
- test_v190_radios_dde_forecast.py
- test_v170_display_rotor_ota.py
- YaesuText
- _Gauge
- hashlib
- test_v171_i18n.py
- FT847
- RotctldRotor
- form_sizing.py
- app.py
- LcdDisplay
- KenwoodText
- LocalStatusServer
- cat.py
- json
- test_v1313_update_prompt.py
- satinfo.py
- build_payload
- make_satellite
- test_support_core.py
- test_v194_tle_alpha5.py
- test_v138_so50_catalog.py
- document
- sdr.py
- SdrReceiver
- test_v198_reversa_fixes.py
- SupportService
- telemetry.py
- test_core.py
- test_v130_catalog_aos.py
- test_v136_cat_framing.py
- test_kiss_client_receives_soundmodem_frames
- quality.py
- ResourceMeter
- WaterfallWidget
- client.py
- test_v171_web_lan.py
- .drain
- verify
- .start
- time
- test_v197_satnogs_bulk.py
- SupportDialog
- env
- test_web_ui.py
- typing
- media.py
- .build_rotor_settings
- .saved_station
- test_profile.py
- include
- ui_scale.py
- sat_tool/__init__.py
- RotorCompass
- Identidade visual — PT2VHF Sat Tool (proposta inicial)
- Homologação em campo — PT2VHF Sat Tool (a partir da v1.9.3)
- jobs
- re
- single_instance.py
- .try_auto_update
- .rotor_profile
- FT817
- os
- build
- properties
- enabled
- test_v171_radio_displays.py
- on
- with
- DopplerDispatcher
- update_failure_message
- test_cat_writes_only_safe_commands_in_simulation
- firewall_rule_present
- ConfigSchema
- Sprint ativa — prioridades e aceite
- Reversa
- publish_site
- properties
- suggested_amounts
- test_v181_ota_relaunch.py
- validate
- prepare_release
- test_signpath_ci.py
- test_v192_bezel.py
- Interface operacional renovada — v1.0.2
- test_v181_tle_sources.py
- BACKLOG.md
- Informações → Sobre (interpretação provisória da solicitação)
- v1.3.12 — distribuição Windows 10/11 x64 e diagnóstico contínuo Auto CAT (16/10/2026)
- P0/P1 — Auto CAT contínuo, padrão de 2 h, layout e categorias da aba Satélites (16/10/2026)
- StrictJson
- support.schema.json
- SerialCAT
- next_in
- config_version
- translate_page
- key
- merchant_name
- PolishTranslator

## God Nodes (most connected - your core abstractions)
1. `MainWindow` - 232 edges
2. `PT2VHF Sat Tool` - 63 edges
3. `SdrPanel` - 60 edges
4. `Auditoria do backlog ativo — 05/11/2026 (revisado para v1.3.18)` - 56 edges
5. `RotorUiMixin` - 55 edges
6. `Config` - 43 edges
7. `PT2VHF Sat Tool — backlog` - 37 edges
8. `LocalStatusServer` - 36 edges
9. `document()` - 35 edges
10. `SstvPanel` - 33 edges

## Surprising Connections (you probably didn't know these)
- `Detalhamento dos itens resolvidos na v1.7.0` --references--> `LcdState`  [INFERRED]
  BACKLOG.md → sat_tool/lcd.py
- `v1.9.9 (07/12/2026) — Apoie o projeto (PT2VHF Support)` --references--> `key_id()`  [INFERRED]
  BACKLOG.md → sat_tool/support/crypto.py
- `Pendentes` --references--> `top_button_style()`  [INFERRED]
  BACKLOG.md → sat_tool/app.py
- `BUG crítico — Win7 não responde / Win10 encerra inesperadamente (v1.1.1)` --references--> `TS2000`  [INFERRED]
  BACKLOG.md → sat_tool/cat.py
- `Pendentes` --references--> `refresh_all_transmitters()`  [INFERRED]
  BACKLOG.md → sat_tool/catalog.py

## Import Cycles
- None detected.

## Communities (157 total, 32 thin omitted)

### Community 1 - "PT2VHF Sat Tool"
Cohesion: 0.03
Nodes (62): Abrir no navegador (local ou rede LAN), Ajustes adicionais v1.3.8 — CAT online e agenda automática, Atualização automática dentro do aplicativo, Code signing policy (política de assinatura de código), Correção de controle CAT v1.3.3 — **sub-receptor FC em vez de VFO B FB**, Correção de estabilidade v1.1.2 — fechamento inesperado / travamento, Correção v1.3.1 — sintonia automática CAT ao conectar (15/10/2026), Descrição do aplicativo (+54 more)

### Community 2 - "pytest"
Cohesion: 0.08
Nodes (9): parse_coordinate_fields(), sanitize_map_pick(), valid_coordinates(), maidenhead_to_latlon(), test_numeric_edit_accepts_brazilian_decimal_comma(), test_reject_untrusted_or_out_of_range_map_values(), test_wgs84_pick_boundaries_and_precision(), test_grid_4_char_center_and_finer_subsquare_in_brasilia() (+1 more)

### Community 3 - "subprocess"
Cohesion: 0.07
Nodes (22): test_operator_window_constructs_with_new_layout(), test_every_model_renders_with_clickable_keys(), test_window_settings_tabs_cat_details_and_pass_table(), test_theme_applies_live_and_restores(), test_all_models_render_all_keys_at_any_width(), test_window_cycles_keys_and_detaches_display(), test_rotor_settings_and_bar_in_window(), test_sdr_dock_does_not_reopen_after_operator_hides_it() (+14 more)

### Community 5 - ".track_cat_frequencies"
Cohesion: 0.08
Nodes (21): test_below_horizon_keeps_tuning_even_with_legacy_false(), test_crosses_aos_los_without_interrupting_auto_cat(), test_disabled_and_sat_off_do_not_write_outside_horizon(), test_horizon_independent_prediction_and_readback_scheduler(), StyledIndicator, test_cat_sync_uses_current_predicted_vs_readback_not_old_requested(), test_catsync_never_claims_success_with_stale_radio_reads(), test_fast_cat_scheduler_polls_actual_radio_frequencies_independently() (+13 more)

### Community 6 - "Auditoria do backlog ativo — 05/11/2026 (revisado para v1.3.18)"
Cohesion: 0.04
Nodes (49): Auditoria do backlog ativo — 05/11/2026 (revisado para v1.3.18), Detalhamento dos itens resolvidos na v1.7.0, [P0] Auto CAT contínuo — sincronização em tempo real sem botão manual (16/10/2026), [P0] Sintonia CAT falhou não significa rádio desconectado (16/10/2026), [P1] Alarme de aproximação AOS — popup sonoro 30 s antes do horizonte (15/10/2026), [P1] Auto CAT habilitado por padrão em novas instalações (16/10/2026), [P1] CAT TS-2000 — modos SAT, MAIN TX/SUB RX e perfis de bandas (16/10/2026), [P1] Catálogo orbital incompleto — SO-50, múltiplas fontes e categorias (15/10/2026) (+41 more)

### Community 7 - ".auto_tune_selected_satellite"
Cohesion: 0.09
Nodes (5): BUG v1.0.2 — ao selecionar satélite/transponder, RX/TX não seguem Doppler, blocked(), task(), position(), frequency_prediction()

### Community 8 - ".init_ui"
Cohesion: 0.05
Nodes (5): branding_asset(), close_welcome(), tick(), flag_icon(), set_locale()

### Community 10 - "i18n_runtime.py"
Cohesion: 0.11
Nodes (25): combo_items(), _fill(), install(), _keep_space(), _load_dynamic(), _original(), retranslate_all(), table_items() (+17 more)

### Community 11 - "test_updater.py"
Cohesion: 0.09
Nodes (21): characteristics_text(), operational_characteristics(), orbital_characteristics(), install_flavor(), parse_checksum_manifest(), select_release(), version_tuple(), sample_release() (+13 more)

### Community 12 - "operations.py"
Cohesion: 0.18
Nodes (12): paired_linear_uplink(), clock_text(), orbital_age_days(), select_channel(), select_next_pass(), select_selected_satellite_pass(), status_at(), test_transponder_inverted() (+4 more)

### Community 13 - "lcd_radios.py"
Cohesion: 0.20
Nodes (25): freq_parts(), LcdState, _count(), _keys(), _meter(), paint_ft817(), paint_ft847(), paint_ft897() (+17 more)

### Community 14 - "rig_with_sim"
Cohesion: 0.09
Nodes (20): RadioState, rig_with_sim(), test_cat_main_control_guard_does_not_send_any_frequency_or_mode_writes(), test_doppler_updates_sat_uplink_fb_not_independent_fc(), test_radio_poll_tracks_sat_uplink_from_fb_not_independent_fc(), test_read_only_diagnostic_reports_actual_radio_frequency_and_mode(), test_rx_only_does_not_tune_tx_sub_frequency(), test_sat_mode_required_before_any_frequency_writes() (+12 more)

### Community 15 - ".background_result"
Cohesion: 0.09
Nodes (10): format_duration(), task(), load_transmitters(), normalized_satellite_search(), satellite_search_text(), now_utc(), render_service(), test_search_finds_so131_by_every_name() (+2 more)

### Community 16 - "PT2VHF Sat Tool — backlog"
Cohesion: 0.06
Nodes (35): BUG crítico — Win7 não responde / Win10 encerra inesperadamente (v1.1.1), BUG — Obter coordenadas do computador: provedor de localização indisponível (13/10/2026), BUG v1.1.0 — Instalador x64 rejeita Windows 10 (correção v1.1.1), Configurações — conexão CAT e rádio, Configurações — marcar a localização da estação diretamente no mapa, Configurações — Satélites amadores e favoritos da página principal, Configurações — TLE e efemérides orbitais (OMM principal), Correção v0.1.3 — NumPy (+27 more)

### Community 18 - "SstvPanel"
Cohesion: 0.08
Nodes (5): qimage_from_rgb(), rgb_from_qimage(), SstvPanel, SstvWorker, stamp()

### Community 19 - "core.py"
Cohesion: 0.20
Nodes (8): work(), ground_track(), ground_track_between(), predict_passes(), Station, track_period_bounds(), test_station_limits(), test_track_windows_modes_midnight_and_last_pass()

### Community 20 - "test_v140_rigs.py"
Cohesion: 0.10
Nodes (6): bcd_frequency(), parse_bcd_frequency(), FakeFT817, FakeSocket, test_bcd_frequency_examples(), test_normalize_mode_from_satnogs_names()

### Community 21 - "test_geolocation.py"
Cohesion: 0.11
Nodes (13): GeoFix, lookup_approximate_ip(), nmea_checksum_valid(), _nmea_degrees(), parse_nmea_position(), read_gps_serial(), _sentence(), test_geofix_checks_bounds_non_finite_and_optional_altitude() (+5 more)

### Community 22 - "GS232Rotor"
Cohesion: 0.10
Nodes (9): available_ports(), GS232Rotor, move_command(), parse_position(), probe_port(), task(), FakeRotorSerial, test_rotor_protocol_and_safety_commands() (+1 more)

### Community 23 - "catalog.py"
Cohesion: 0.17
Nodes (19): age_hours(), cache_path(), _fetch_transmitter_pages(), load_group_omm(), load_omm(), load_orbits(), load_tle(), parse_tle() (+11 more)

### Community 24 - "updater.py"
Cohesion: 0.05
Nodes (22): asset_name(), callsign_param(), check_for_update(), check_pending_update(), helper_creation_flags(), is_official_asset(), launch_staged_update(), mark_update_pending() (+14 more)

### Community 25 - "web_ui.py"
Cohesion: 0.13
Nodes (8): client_allowed(), lan_ipv4_candidates(), pin_hash(), _private_ipv4(), valid_pin(), test_lan_candidates_are_private_ipv4_only_and_unique(), test_pin_lockout_after_repeated_failures(), test_public_addresses_are_refused_and_private_ones_allowed()

### Community 26 - "rtl_driver.py"
Cohesion: 0.08
Nodes (22): _bundle_root(), diagnose(), install_winusb(), linux_needs_setup(), linux_setup(), linux_setup_script(), linux_usb_present(), needs_preparation() (+14 more)

### Community 27 - "pathlib"
Cohesion: 0.08
Nodes (6): EventJournal, safe_extract_portable(), test_safe_portable_archive_requires_flag_and_rejects_traversal(), test_log_journal_exports_beyond_visible_4000_lines_and_cat_raw(), test_log_rotation_keeps_previous_history(), test_log_export_includes_rx_debug()

### Community 28 - "DisplayWindow"
Cohesion: 0.11
Nodes (6): DisplayWindow, screen_for(), test_saved_screen_falls_back_to_primary(), __init__(), x(), y()

### Community 29 - "lcd.py"
Cohesion: 0.11
Nodes (11): countdown_parts(), countdown_text(), format_radio_hz(), indicator_tags(), paint_classic(), paint_ts2000(), smeter_text(), text_width() (+3 more)

### Community 30 - "sstv.py"
Cohesion: 0.08
Nodes (23): decode_audio(), encode(), fit_image(), Image, _martin(), Mode, _pd(), read_wav() (+15 more)

### Community 31 - "TS2000"
Cohesion: 0.15
Nodes (8): [P0] TS-2000 SAT ON mas CAT não lê/sintoniza — diagnóstico SA e UI visível (15/10/2026), decode_satellite_status(), parse_frequency(), parse_meter(), parse_power_setting(), parse_smeter(), TS2000, test_cat_telemetry_strict_parsers()

### Community 32 - "numpy"
Cohesion: 0.14
Nodes (12): Demodulator, FirDecimator, lowpass_taps(), Mixer, power_spectrum_db(), _peak(), test_fm_demod_recovers_tone_at_offset(), test_spectrum_peak_position() (+4 more)

### Community 34 - "Rigctld"
Cohesion: 0.16
Nodes (7): normalize_mode(), Rigctld, test_rigctld_rx_and_split_tx(), ScriptedSocket, test_a3_rigctld_desconectar_nao_reabre(), test_a3_rigctld_sem_resposta_na_conexao_fecha_o_socket(), test_a3_rigctld_timeout_nao_desalinha_as_respostas()

### Community 35 - "rotor_ui.py"
Cohesion: 0.16
Nodes (12): antenna_line(), calibrated_north_offset(), jog_target(), needs_move(), plan_pass(), fits(), flip(), RotorProfile (+4 more)

### Community 36 - "Decoder"
Cohesion: 0.16
Nodes (4): Decoder, hz_to_value(), _lowpass(), ycc_to_rgb()

### Community 37 - "threading"
Cohesion: 0.12
Nodes (13): _ft817_read(), _open(), probe_ft817(), probe_ts2000(), scan(), ScanResult, _thread(), factory_for() (+5 more)

### Community 40 - "rigs.py"
Cohesion: 0.12
Nodes (9): civ_frame(), civ_frequency(), icom_model_for_address(), parse_civ_frequency(), FakeCiv, test_civ_frequency_matches_the_ic746_line_from_pu2mus(), DualCiv, _ptt_frames() (+1 more)

### Community 41 - "crash_diagnostics.py"
Cohesion: 0.12
Nodes (19): main(), Events, main(), run(), _append_event(), clean_shutdown(), diagnostic_dir(), heartbeat() (+11 more)

### Community 42 - "_Seven"
Cohesion: 0.07
Nodes (9): _Digital, make_style(), make_radio_style(), _Seven847, _Tft705, theme_for(), _Vfd790, _seg_polys() (+1 more)

### Community 43 - "lcd_bezel.py"
Cohesion: 0.13
Nodes (7): _font(), glass(), _knob(), layout(), paint_background(), paint_overlay(), _text()

### Community 44 - "Icom"
Cohesion: 0.25
Nodes (5): Icom, test_icom_driver_tunes_skips_echo_and_never_keys_ptt(), test_icom_wrong_address_times_out(), test_icom_9700_same_rig_uses_sub_for_rx_main_for_tx_and_sat_mode(), test_icom_single_band_rig_keeps_vfo_split()

### Community 45 - "RxAudioDebug"
Cohesion: 0.21
Nodes (3): RxAudioDebug, test_disabled_debug_writes_nothing(), test_log_records_summary_underrun_retune_and_gui_stall_with_stack()

### Community 46 - "test_v113_batch_doppler.py"
Cohesion: 0.17
Nodes (8): cat_doppler_allowed(), change_selection(), transmitter_batch_ids(), test_batch_default_habilitados_and_single_or_filtered(), test_bulk_selection_all_without_cached_transponders(), test_cat_out_of_view_setting_defaults_on_and_persists(), test_predicted_doppler_independent_of_visibility_and_cat_protected(), test_full_frequency_update_includes_unselected_and_unfiltered_satellites()

### Community 47 - "appearance.py"
Cohesion: 0.21
Nodes (11): contrast_ratio(), display_dim(), _hex(), is_alert(), luminance(), _rgb(), text_contrast(), transform() (+3 more)

### Community 48 - "test_v110_features.py"
Cohesion: 0.14
Nodes (8): format_frequency(), frequency_label(), parse_mhz_input(), test_display_entry_roundtrip(), test_radio10_requested_format_and_full_hz_display(), test_reject_ambiguous_frequency_inputs(), test_satnogs_failed_second_page_preserves_prior_cache(), test_transponder_frequency_cache_is_written_only_after_full_valid_response()

### Community 49 - "sdr_panel.py"
Cohesion: 0.12
Nodes (6): AudioRing, make_dock(), RingDevice, test_ring_plays_continuously_with_clock_drift_and_bursty_producer(), test_ring_silence_before_prime_and_recovers(), test_ring_counts_drops()

### Community 50 - "diagnostics.py"
Cohesion: 0.10
Nodes (12): AfskDemodulator, build_ui_frame(), crc_x25(), decode_address(), encode_address(), fcs_ok(), frame_to_text(), HdlcDeframer (+4 more)

### Community 51 - "test_v190_radios_dde_forecast.py"
Cohesion: 0.14
Nodes (7): available(), dde_mode(), DdeServer, tracking_text(), test_dde_server_answers_a_real_dde_client(), test_forecast_window_opens_from_the_main_window(), test_orbitron_tracking_text_for_wispdde()

### Community 52 - "test_v170_display_rotor_ota.py"
Cohesion: 0.11
Nodes (7): radial_kmh_text(), make_radio(), SlowSA, test_ab_swap_refused_explains_panel_fallback(), test_ab_swap_waits_for_radio_readback(), test_dot_matrix_dots_always_on_integer_pixels(), test_radial_velocity_in_kmh()

### Community 53 - "YaesuText"
Cohesion: 0.17
Nodes (4): YaesuText, FakeYaesuText, test_yaesu_text_ft991a_rx_vfo_a_tx_vfo_b_no_ptt(), test_yaesu_text_waits_while_transmitting()

### Community 54 - "_Gauge"
Cohesion: 0.15
Nodes (5): AzimuthGauge, ElevationGauge, _fmt(), _Gauge, _pen()

### Community 55 - "hashlib"
Cohesion: 0.29
Nodes (5): fingerprint(), main(), sha256(), vtuple(), write_parts()

### Community 56 - "test_v171_i18n.py"
Cohesion: 0.24
Nodes (7): resolve_language(), translated(), test_six_languages_have_core_satellite_controls(), test_env_override_for_system_language(), test_language_resolution_from_system(), test_ten_languages_cover_every_catalogued_string(), test_top_menu_switches_language_live_and_every_visible_string_is_translated()

### Community 57 - "FT847"
Cohesion: 0.19
Nodes (4): FT847, FakeFT847, test_ft847_alone_uses_main_vfo(), test_ft847_sat_mode_full_duplex()

### Community 58 - "RotctldRotor"
Cohesion: 0.21
Nodes (6): make_rotor(), parse_address(), probe_rotctld(), RotctldRotor, test_parse_address(), test_rotctld_read_move_stop_and_errors()

### Community 59 - "form_sizing.py"
Cohesion: 0.17
Nodes (11): v1.7.1 — estilos de rádio, rotores, aparência, idiomas e acesso pela rede (11/11/2026), _add_trailing_space(), _advance(), combo_width(), fit_combo_to_current(), fit_settings(), fit_widget(), keep_combo_fitted() (+3 more)

### Community 60 - "app.py"
Cohesion: 0.09
Nodes (18): add_alert(), due_alerts(), find_alert(), _parse(), remove_alert(), sync_with_passes(), _single_instance_mutex(), aos_label() (+10 more)

### Community 62 - "KenwoodText"
Cohesion: 0.19
Nodes (3): KenwoodText, FakeKenwood, test_kenwood_text_driver_split_without_ptt()

### Community 63 - "LocalStatusServer"
Cohesion: 0.18
Nodes (3): detect_lan_ipv4(), LocalStatusServer, test_remote_presence_and_last_access_diagnostics()

### Community 64 - "cat.py"
Cohesion: 0.27
Nodes (5): classify_port_error(), parse_extra(), port_error_text(), test_busy_and_other(), test_missing_port_is_explained()

### Community 65 - "json"
Cohesion: 0.11
Nodes (18): application_dir(), Config, installer_choices_file(), test_legacy_out_of_view_false_is_migrated_to_always_on(), test_already_checked_is_not_duplicated(), test_automatic_selection_is_left_alone(), test_existing_selection_gains_so131_once_without_unchecking_anything(), test_new_install_has_so131() (+10 more)

### Community 66 - "test_v1313_update_prompt.py"
Cohesion: 0.15
Nodes (7): fake_window(), FakeBox, FakeConfig, setup(), test_later_snoozes_same_version_for_24_hours(), test_no_prompt_during_download_or_over_another_dialog(), test_update_now_starts_the_version_button_flow()

### Community 67 - "satinfo.py"
Cohesion: 0.21
Nodes (8): cache_dir(), _date(), fetch_info(), image_data_uri(), info_html(), load_cached(), _wikipedia_summary(), test_info_html_complete_partial_and_offline()

### Community 68 - "build_payload"
Cohesion: 0.06
Nodes (21): build_payload(), _cnpj(), _cpf(), crc16(), format_amount(), key_type(), merchant_text(), parse_amount() (+13 more)

### Community 69 - "make_satellite"
Cohesion: 0.15
Nodes (11): make_satellite(), duration_text(), forecast_passes(), local(), open_forecast(), calculate(), work(), export() (+3 more)

### Community 70 - "test_support_core.py"
Cohesion: 0.09
Nodes (16): build_signature_file(), decode_public_key(), parse_signature_file(), SecurityError, SupportError, check_validity(), _depth(), _link() (+8 more)

### Community 71 - "test_v194_tle_alpha5.py"
Cohesion: 0.32
Nodes (4): tle_catalog_number(), tle_to_omm(), test_alpha5_catalog_numbers(), test_r4uab_feed_with_alpha5_keeps_luca1_and_propagates()

### Community 72 - "test_v138_so50_catalog.py"
Cohesion: 0.21
Nodes (8): cat_band(), cat_pair_diagnostic(), prioritized_transponders(), test_duplicate_satnogs_145850_436795_is_not_double_listed(), test_other_satellites_prefer_crossband_not_telemetry(), test_satnogs_transmitter_rows_can_be_telemetry_first(), test_so50_145850_436795_is_crossband_not_same_band(), test_telemetry_or_same_band_entry_cannot_preempt_so50_voice()

### Community 73 - "document"
Cohesion: 0.16
Nodes (5): TransportError, document(), encode(), FakeServer, Service

### Community 74 - "sdr.py"
Cohesion: 0.10
Nodes (12): detect_devices(), _librtlsdr(), open_error_help(), RtlSource, got(), run(), SdrDevice, SdrSettings (+4 more)

### Community 75 - "SdrReceiver"
Cohesion: 0.07
Nodes (11): float_to_pcm16(), PassRecorder, ReceiverStatus, SdrReceiver, SimulatedSource, _run(), test_receiver_tracks_doppler_and_decodes_afsk(), test_small_doppler_steps_do_not_retune_center() (+3 more)

### Community 76 - "test_v198_reversa_fixes.py"
Cohesion: 0.13
Nodes (9): local_host_header(), _free_port(), _get(), SilentSerial, test_a4_settings_corrompido_abre_com_padroes(), test_a4_settings_que_nao_e_objeto(), test_a4_settings_valido_nao_e_tocado(), test_a5_host_local_aceito_e_rebinding_recusado() (+1 more)

### Community 77 - "SupportService"
Cohesion: 0.10
Nodes (5): create_service(), SupportService, atomic_write(), default_state(), Store

### Community 78 - "telemetry.py"
Cohesion: 0.11
Nodes (12): work(), _coord(), make_record(), pipeline_for(), sids_payload(), TelemetryDecoder, TelemetryLog, upload_to_satnogs() (+4 more)

### Community 79 - "test_core.py"
Cohesion: 0.18
Nodes (12): frequency_command(), satellite_mode_command(), doppler_frequencies(), transponder_options(), test_approaching_doppler_downlink_higher_uplink_lower(), test_cat_frequency_encoding(), test_cat_rejects_wrong_channel(), test_cat_sat_mode_keeps_memory_channel() (+4 more)

### Community 80 - "test_v130_catalog_aos.py"
Cohesion: 0.21
Nodes (6): eta_seconds(), selected_aos_alarm(), merge_orbits(), test_eta_requires_samples_and_never_goes_negative(), test_many_groups_deduplicate_by_norad_and_keep_categories(), test_selected_aos_alert_never_fires_for_other_satellites()

### Community 81 - "test_v136_cat_framing.py"
Cohesion: 0.20
Nodes (6): radio(), SplitCAT, test_fragmented_cat_readback_confirms_tune_without_write_replay(), test_incomplete_reply_never_claims_success(), test_split_frames_reassemble_to_complete_sa_fa_fb_fc_md(), test_unrelated_complete_reply_is_not_accepted_for_fa()

### Community 82 - "test_kiss_client_receives_soundmodem_frames"
Cohesion: 0.18
Nodes (7): kiss_escape(), kiss_unescape(), KissDecoder, KissTcpClient, test_kiss_decoder_splits_and_unescapes(), test_kiss_client_receives_soundmodem_frames(), serve()

### Community 83 - "quality.py"
Cohesion: 0.16
Nodes (13): in_shadow(), pass_quality(), PassQuality, sample_pass(), score_pass(), sun_unit_vector(), q(), synthetic() (+5 more)

### Community 84 - "ResourceMeter"
Cohesion: 0.22
Nodes (3): ProcessUsage, ResourceMeter, test_process_usage_reports_cpu_and_memory()

### Community 86 - "client.py"
Cohesion: 0.10
Nodes (8): Diferenças em relação ao Mesh Analyzer, fetch(), NoRedirect, _open(), ssl_context(), tls_context(), Client, Response

### Community 87 - "test_v171_web_lan.py"
Cohesion: 0.26
Nodes (7): call(), control(), free_port(), login(), test_controls_blocked_when_disabled_and_need_pin_header_and_session(), test_display_png_route(), test_rotating_key_drops_old_links_and_sessions_and_sessions_expire()

### Community 89 - "verify"
Cohesion: 0.15
Nodes (9): Bibliotecas, Comportamento (resumo do contrato), Configuração publicada (igual para todos os programas), PT2VHF Support no Sat Tool — tela "Apoie o projeto", Testes, key_id(), verify(), Signature (+1 more)

### Community 90 - ".start"
Cohesion: 0.23
Nodes (8): auth(), do_GET(), do_POST(), json(), respond(), _QuickHTTPServer, validate_control(), test_validate_control_never_accepts_ptt_or_raw_cat()

### Community 91 - "time"
Cohesion: 0.13
Nodes (5): _stamp(), busy_gui_routine(), FakeDongle, make_source(), test_streaming_source_keeps_reading_while_demodulation_takes_time()

### Community 92 - "test_v197_satnogs_bulk.py"
Cohesion: 0.17
Nodes (5): Response, test_bulk_transmitters_cancel_keeps_cache(), test_bulk_transmitters_one_request_grouped_locally(), get(), test_catnr_falls_back_to_satnogs_tle()

### Community 93 - "SupportDialog"
Cohesion: 0.13
Nodes (4): qr_image(), _read_only_line(), SupportDialog, unavailable_status()

### Community 94 - "env"
Cohesion: 0.22
Nodes (18): steps, steps, QT_QPA_PLATFORM, QTWEBENGINE_CHROMIUM_FLAGS, SITE_DEPLOY_TOKEN, WDK_URL, steps, steps (+10 more)

### Community 95 - "test_web_ui.py"
Cohesion: 0.26
Nodes (5): call(), free_port(), test_dashboard_http_is_read_only_and_no_cat_routes(), test_lan_requires_random_token_and_uses_http_only_cookie(), test_reject_privileged_or_invalid_port()

### Community 97 - "typing"
Cohesion: 0.23
Nodes (7): describe(), distance_bearing(), latlon_to_maidenhead(), parse(), test_message_status_and_telemetry(), test_mic_e_and_non_aprs(), test_position_digipeater_distance_and_locator()

### Community 98 - "media.py"
Cohesion: 0.26
Nodes (5): find_photo(), photo_html(), _plain(), test_metadata_image_is_escaped(), test_no_imaginary_photo_for_short_name()

### Community 99 - ".build_rotor_settings"
Cohesion: 0.23
Nodes (3): group(), label(), form()

### Community 100 - ".saved_station"
Cohesion: 0.09
Nodes (3): work(), progress(), footprint()

### Community 101 - "test_profile.py"
Cohesion: 0.16
Nodes (15): Pendentes, capability(), choose_satellites(), freq_band(), normalize_modes(), row_modes(), test_default_hints_are_not_operational_confirmations(), test_matching_respects_bands_and_rx_only() (+7 more)

### Community 102 - "include"
Cohesion: 0.20
Nodes (10): architecture, dependencies, inno_arch, min_windows, os, pyinstaller, pytest, python (+2 more)

### Community 103 - "ui_scale.py"
Cohesion: 0.14
Nodes (11): apply_before_qt(), choose_scale(), clamp(), current_scale(), learn_from_window(), windows_work_area_height(), run_gui(), test_apply_sets_qt_scale_factor_and_respects_user_value() (+3 more)

### Community 107 - "Identidade visual — PT2VHF Sat Tool (proposta inicial)"
Cohesion: 0.20
Nodes (7): Aplicação planejada, Ativos vetoriais (fontes), Controle de mudança, Direção de marca, Identidade visual — PT2VHF Sat Tool (proposta inicial), Paleta, Tipografia

### Community 108 - "Homologação em campo — PT2VHF Sat Tool (a partir da v1.9.3)"
Cohesion: 0.22
Nodes (8): 1. Atualização automática (OTA), 2. Rotor G-5400B pelo ERC-M (GS-232) — depende do cabo, 3. Rádios por CAT, 4. RTL-SDR, 5. Tela e display, 6. Rede e idiomas, 7. Catálogo de satélites, Homologação em campo — PT2VHF Sat Tool (a partir da v1.9.3)

### Community 109 - "jobs"
Cohesion: 0.13
Nodes (14): name, needs, runs-on, jobs, build_unix, release, name, permissions (+6 more)

### Community 110 - "re"
Cohesion: 0.16
Nodes (10): run_qt(), test_dependencies_are_declared_and_pinned(), test_dialog_failures_show_unavailable_and_never_raise(), test_dialog_with_signed_configuration_generates_pix_and_opens_only_validated_links(), test_main_window_button_about_tab_and_no_automatic_fetch(), test_no_tracking_external_qr_or_weakened_tls(), test_production_trust_anchor_only_and_no_private_keys_in_the_repository(), test_remote_web_panel_has_no_support_routes() (+2 more)

### Community 111 - "single_instance.py"
Cohesion: 0.14
Nodes (4): bring_to_front(), notify_running(), server_name(), SingleInstance

### Community 112 - ".try_auto_update"
Cohesion: 0.25
Nodes (3): _auto_self(), test_auto_update_defers_during_operation_and_respects_option_and_backoff(), test_auto_update_installs_without_prompt_when_free()

### Community 114 - "FT817"
Cohesion: 0.28
Nodes (4): FT817, test_ft817_holds_frequency_while_transmitting(), test_ft817_rx_and_split_tx_toggles_vfo_and_never_ptt(), test_a2_ft817_sem_resposta_fecha_a_porta()

### Community 115 - "os"
Cohesion: 0.17
Nodes (3): build(), main(), test_build_deb_layout()

### Community 116 - "build"
Cohesion: 0.15
Nodes (14): env, name, needs, runs-on, strategy, strategy, APP_VERSION, SIGNPATH_ARTIFACT_CONFIG_SLUG (+6 more)

### Community 117 - "properties"
Cohesion: 0.13
Nodes (15): description, pattern, type, additionalProperties, required, type, description, pattern (+7 more)

### Community 118 - "enabled"
Cohesion: 0.18
Nodes (12): additionalProperties, properties, required, type, description, type, properties, buy_me_a_coffee (+4 more)

### Community 119 - "test_v171_radio_displays.py"
Cohesion: 0.39
Nodes (4): run(), test_light_key_cycles_only_allowed_colours_and_sdr_feeds_display_scope(), test_radio_models_render_keys_scope_and_restricted_backlights(), test_ft847_and_ft817_styles_render()

### Community 120 - "on"
Cohesion: 0.29
Nodes (7): on, pull_request, push, workflow_dispatch, branches, branches, tags

### Community 121 - "with"
Cohesion: 0.10
Nodes (20): with, api-token, architecture, artifact-configuration-slug, github-artifact-id, if-no-files-found, name, organization-id (+12 more)

### Community 126 - "firewall_rule_present"
Cohesion: 0.26
Nodes (7): task(), firewall_rule_args(), firewall_rule_name(), firewall_rule_present(), _hidden(), request_windows_firewall_rule(), test_firewall_rule_is_port_only_private_profile_and_local_subnet()

### Community 128 - "Sprint ativa — prioridades e aceite"
Cohesion: 0.33
Nodes (6): Critério de liberação, P0 · Controle CAT contínuo — HOMOLOGADO em 06/11/2026 (v1.5.0), P1 · Aviso AOS 10 s — não entregue na v1.3.17, P1/P2 · Pendências anteriores mantidas, P1 · Responsividade da aba Operação — capturas de 05/11, Sprint ativa — prioridades e aceite

### Community 129 - "Reversa"
Cohesion: 0.33
Nodes (5): Como usar, Comportamento ao ativar, graphify, Regra não-negociável, Reversa

### Community 130 - "publish_site"
Cohesion: 0.20
Nodes (10): GH_TOKEN, RELEASE_TAG, SITE_REPO, publish_site, concurrency, env, if, name (+2 more)

### Community 131 - "properties"
Cohesion: 0.18
Nodes (11): const, maxLength, type, additionalProperties, description, properties, required, type (+3 more)

### Community 132 - "suggested_amounts"
Cohesion: 0.20
Nodes (10): maximum, minimum, type, suggested_amounts, description, items, maxItems, minItems (+2 more)

### Community 135 - "prepare_release"
Cohesion: 0.33
Nodes (6): prepare_release, release_tag, version, name, outputs, runs-on

### Community 136 - "test_signpath_ci.py"
Cohesion: 0.36
Nodes (6): render(), test_artifact_configuration_enforces_metadata(), test_exe_and_setup_carry_product_name_and_version_metadata(), test_installer_is_built_from_the_signed_exe_and_checksums_come_after_signing(), test_signing_is_gated_by_both_secrets_and_skipped_on_pull_requests(), _workflow()

### Community 138 - "test_v192_bezel.py"
Cohesion: 0.60
Nodes (3): _run(), test_bezel_renders_every_model_and_keys_click(), test_bezel_settings_apply_live_and_persist()

### Community 139 - "Interface operacional renovada — v1.0.2"
Cohesion: 0.50
Nodes (4): Importante sobre validação, Interface operacional renovada — v1.0.2, Mapa corrigido (HTTP 418), Ícone oficial em todos os executáveis

### Community 140 - "test_v181_tle_sources.py"
Cohesion: 0.17
Nodes (5): _tle_float(), Response, test_new_sources_are_on_by_default_and_added_once_to_old_configs(), test_tle_fields_with_implicit_exponent(), test_tle_sources_become_categories_and_merge_with_celestrak()

### Community 141 - "BACKLOG.md"
Cohesion: 0.50
Nodes (3): Escopo implementado na branch release/v1.3.18 — verificar CI e instalação real, v1.10.0 (12/12/2026) — privacidade no instalador e preparo da assinatura SignPath, v1.9.9 (07/12/2026) — Apoie o projeto (PT2VHF Support)

### Community 149 - "support.schema.json"
Cohesion: 0.29
Nodes (6): additionalProperties, description, required, $schema, title, type

### Community 151 - "next_in"
Cohesion: 0.33
Nodes (3): fit_aspect(), next_in(), test_next_in_and_aspect_helpers()

### Community 152 - "config_version"
Cohesion: 0.40
Nodes (5): description, maximum, minimum, type, config_version

### Community 153 - "translate_page"
Cohesion: 0.40
Nodes (4): locale(), translate_page(), cardinal(), test_map_page_and_rotor_compass_follow_the_language()

### Community 154 - "key"
Cohesion: 0.50
Nodes (4): description, maxLength, type, key

### Community 155 - "merchant_name"
Cohesion: 0.50
Nodes (4): description, maxLength, type, merchant_name

## Knowledge Gaps
- **32 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `MainWindow` connect `MainWindow` to `pytest`, `RotorUiMixin`, `.track_cat_frequencies`, `.auto_tune_selected_satellite`, `.init_ui`, `.log`, `.background_result`, `core.py`, `test_geolocation.py`, `catalog.py`, `updater.py`, `pathlib`, `DisplayWindow`, `TS2000`, `crash_diagnostics.py`, `appearance.py`, `test_v170_display_rotor_ota.py`, `app.py`, `LcdDisplay`, `LocalStatusServer`, `json`, `test_v1313_update_prompt.py`, `make_satellite`, `test_v138_so50_catalog.py`, `ResourceMeter`, `SupportDialog`, `.check_pass_alerts`, `.build_rotor_settings`, `.saved_station`, `.save`, `.try_auto_update`, `firewall_rule_present`?**
  _High betweenness centrality (0.175) - this node is a cross-community bridge._
- **Are the 30 inferred relationships involving `MainWindow` (e.g. with `TS2000` and `Config`) actually correct?**
  _`MainWindow` has 30 INFERRED edges - model-reasoned connections that need verification._
- **Should `MainWindow` be split into smaller, more focused modules?**
  _Cohesion score 0.06377551020408163 - nodes in this community are weakly interconnected._
- **Why does `SupportService` connect `SupportService` to `document`, `test_support_core.py`, `build_payload`, `client.py`?**
  _High betweenness centrality (0.052) - this node is a cross-community bridge._
- **Are the 3 inferred relationships involving `SdrPanel` (e.g. with `AudioRing` and `RxAudioDebug`) actually correct?**
  _`SdrPanel` has 3 INFERRED edges - model-reasoned connections that need verification._
- **Should `PT2VHF Sat Tool` be split into smaller, more focused modules?**
  _Cohesion score 0.03225806451612903 - nodes in this community are weakly interconnected._
- **Why does `SstvPanel` connect `SstvPanel` to `sdr_panel.py`, `SdrPanel`, `sstv.py`?**
  _High betweenness centrality (0.037) - this node is a cross-community bridge._