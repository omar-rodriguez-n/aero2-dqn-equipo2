function agente = crear_agente_dqn(obsInfo, actInfo, cfg)
capas = featureInputLayer(obsInfo.Dimension(1), 'Name', 'obs');
for i = 1:numel(cfg.capas)
    capas = [capas
        fullyConnectedLayer(cfg.capas(i), 'Name', sprintf('fc%d', i))
        reluLayer('Name', sprintf('relu%d', i))];
end
capas = [capas
    fullyConnectedLayer(numel(actInfo.Elements), 'Name', 'q')];
critico = rlVectorQValueFunction(dlnetwork(capas), obsInfo, actInfo);
op = rlDQNAgentOptions;
op.SampleTime = cfg.Ts;
op.DiscountFactor = cfg.gamma;
op.ExperienceBufferLength = cfg.buffer;
op.MiniBatchSize = cfg.B;
op.UseDoubleDQN = true;
op.TargetSmoothFactor = cfg.tau;
op.TargetUpdateFrequency = 1;
op.NumWarmStartSteps = cfg.warm;
op.LearningFrequency = 1;
op.MaxMiniBatchPerEpoch = 1;
op.NumEpoch = 1;
op.EpsilonGreedyExploration.Epsilon = cfg.eps0;
op.EpsilonGreedyExploration.EpsilonMin = cfg.epsmin;
op.EpsilonGreedyExploration.EpsilonDecay = cfg.epsdecay;
op.CriticOptimizerOptions = rlOptimizerOptions('LearnRate', cfg.lr, 'GradientThreshold', cfg.gth, 'L2RegularizationFactor', cfg.l2);
agente = rlDQNAgent(critico, op);
end
